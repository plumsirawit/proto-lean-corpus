"""Offline Goedel V2 pilot. Inputs, completions and logs are private audit material."""

from hashlib import sha256
import json
import os
from pathlib import Path
import time

# Locally reviewed offline pilot snapshots, with tokenizer and weight shard digests.
LOCKS = {
    "Formalizer": "2458282bc7015d4d17294ac16dc31ef94b25cef2f106542b5f9716f4d8093d2f",
    "Prover": "496c07f86f4496f8530cec8a3f722e4ae61d764debaeab078f226c1bc498fa87",
}
FENCE = "```"


def validate(folder, role):
    raw = (folder / "pins.json").read_bytes()
    if sha256(raw).hexdigest() != LOCKS[role]:
        raise ValueError("teacher lock")
    pins = json.loads(raw)
    if {p.name for p in folder.iterdir()} != set(pins["files"]) | {"pins.json"}:
        raise ValueError("unexpected model files")
    for filename, expected in pins["files"].items():
        path = folder / filename
        if path.is_symlink() or not path.is_file():
            raise ValueError("unsafe model file")
        checksum = sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(2**22), b""):
                checksum.update(chunk)
        if checksum.hexdigest() != expected:
            raise ValueError("weight or tokenizer drift")
    return pins


def request(role, row, imports):
    if role == "Formalizer":
        message = f"Please autoformalize the following natural language problem statement in Lean 4. Use the following theorem name: target{row['i']}\nThe natural language statement is: \n{row['exercise']}\nUse Mathlib conventions and the supplied variables. End the declaration with := by sorry."
        prefix = row["context"]
    elif role == "Prover":
        message = f"Complete the following Lean 4 code:\n\n{FENCE}lean4\n{imports}{row['statement']} := by\n  sorry\n{FENCE}\nProvide a concise proof using Mathlib."
        prefix = row["statement"] + " := by\n "
    else:
        raise ValueError("unsupported task")
    return message, prefix


def infer(folder: Path, role, rows, imports, stop: Path, limit=256):
    """Submit only reviewed candidate inputs. Return raw completions with no permitted uses."""
    if stop.exists() or not 1 <= len(rows) <= 8 or not 1 <= limit <= 384:
        raise ValueError("pilot stopped or over budget")
    if (
        os.environ.get("HF_HUB_OFFLINE") != "1"
        or os.environ.get("TRANSFORMERS_OFFLINE") != "1"
    ):
        raise ValueError("offline environment required")
    start = time.monotonic()
    pins = validate(folder, role)
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if torch.cuda.mem_get_info()[0] <= 21500 * 1024**2:
        raise ValueError("GPU headroom")
    torch.cuda.set_per_process_memory_fraction(0.45)
    torch.manual_seed(41)
    tokenizer = AutoTokenizer.from_pretrained(
        folder, local_files_only=True, trust_remote_code=False, padding_side="left"
    )
    items = []
    for row in rows:
        text, prefix = request(role, row, imports)
        formatted = tokenizer.apply_chat_template(
            [dict(role="user", content=text)],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        items.append(
            dict(
                i=row["i"],
                prompt=formatted + FENCE + "lean4\n" + imports + prefix,
                prefix=prefix,
            )
        )
    inputs = tokenizer(
        [x["prompt"] for x in items],
        return_tensors="pt",
        padding=True,
        add_special_tokens=False,
    )
    width = inputs.input_ids.shape[1]
    if width > 1024 or stop.exists():
        raise ValueError("input bound")
    model = AutoModelForCausalLM.from_pretrained(
        folder,
        local_files_only=True,
        trust_remote_code=False,
        device_map={"": 0},
        torch_dtype=torch.bfloat16,
        use_safetensors=True,
        attn_implementation="sdpa",
    ).eval()
    inputs = inputs.to("cuda")
    torch.cuda.synchronize()
    begin = time.monotonic()
    if stop.exists():
        raise ValueError("stopped")
    with torch.inference_mode():
        output = model.generate(
            **inputs,
            do_sample=False,
            max_new_tokens=limit,
            pad_token_id=tokenizer.pad_token_id,
            stop_strings=[FENCE],
            tokenizer=tokenizer,
        )
    torch.cuda.synchronize()
    seconds = time.monotonic() - begin
    for row, seq in zip(items, output[:, width:], strict=True):
        row["generated"] = tokenizer.decode(seq, skip_special_tokens=True)
        row["tokens"] = int((seq != tokenizer.pad_token_id).sum())
    return dict(
        items=items,
        pins=pins,
        seed=41,
        limit=limit,
        seconds=seconds,
        elapsed=time.monotonic() - start,
        peak=torch.cuda.max_memory_allocated(),
        tokens=sum(x["tokens"] for x in items),
        torch=torch.__version__,
        uses=[],
    )
