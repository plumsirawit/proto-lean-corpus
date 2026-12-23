"""Experimental lossless wire encoding for the trusted structural observers.

Indentation in Lean's exact expression representation can dominate the
output. Compress only known ASCII space blocks, escaping the marker first.
Reconstruct the original bytes before any existing receipt is interpreted.
"""

import re


RECORD_LIMIT = 16 * 1024**2
TOTAL_LIMIT = 64 * 1024**2
PREFIX = b"PACKED "
MARKERS = (b"TRACK_E ", b"CANDIDATE ", b"BOUNDARIES ")
TOKENS = {b"~0": b"~", b"~a": b" " * 256, b"~b": b" " * 64,
          b"~c": b" " * 16, b"~d": b" " * 4}
TOKEN = re.compile(rb"~[0abcd]|~")


def driver(text: str) -> str:
    """Transform only the fixed trusted JSON emission sites."""
    main = "\nunsafe def main : IO Unit := do\n"
    if text.count(main) != 1:
        raise ValueError("compact observer template drift")
    packer = '''
private def tePackOutput (s : String) : String := Id.run do
  let s := s.replace "~" "~0"
  let s := s.replace (String.ofList (List.replicate 256 ' ')) "~a"
  let s := s.replace (String.ofList (List.replicate 64 ' ')) "~b"
  let s := s.replace (String.ofList (List.replicate 16 ' ')) "~c"
  return s.replace (String.ofList (List.replicate 4 ' ')) "~d"
'''
    expressions = (
        '"TRACK_E " ++ obj.compress',
        '"CANDIDATE " ++ obj.compress',
        '"BOUNDARIES " ++ (Json.arr spans).compress',
        '"BOUNDARIES " ++ (Json.arr rows).compress',
    )
    count = 0
    for expression in expressions:
        old = f"IO.println ({expression})"
        matches = text.count(old)
        if matches > 1:
            raise ValueError("duplicate compact observer emission")
        count += matches
        text = text.replace(old, f'IO.println ("PACKED " ++ tePackOutput ({expression}))')
    if count == 0:
        raise ValueError("missing compact observer emission")
    return text.replace(main, packer + main)


def decode_output(text: str, *, record_limit=RECORD_LIMIT, total_limit=TOTAL_LIMIT) -> str:
    """Decode bounded records, rejecting invalid tokens before expanding them."""
    if not 0 < record_limit <= RECORD_LIMIT or not 0 < total_limit <= TOTAL_LIMIT:
        raise ValueError("invalid compact decoded limit")
    lines = text.encode().split(b"\n")
    if not lines or lines[-1] != b"" or len(lines) == 1:
        raise ValueError("incomplete compact observer output")
    decoded = []
    total = 0
    for line in lines[:-1]:
        if not line.startswith(PREFIX):
            raise ValueError("unexpected compact observer output")
        payload = line[len(PREFIX):]
        size = len(payload) + 1  # Include the original newline.
        for match in TOKEN.finditer(payload):
            replacement = TOKENS.get(match.group())
            if replacement is None:
                raise ValueError("invalid compact observer token")
            size += len(replacement) - len(match.group())
        if size > record_limit or total + size > total_limit:
            raise ValueError("compact observer expansion exceeds limit")
        value = TOKEN.sub(lambda match: TOKENS[match.group()], payload)
        if len(value) + 1 != size or not value.startswith(MARKERS):
            raise ValueError("invalid compact observer record")
        decoded.append(value + b"\n")
        total += size
    return b"".join(decoded).decode()
