"""Incremental arXivRaw metadata inventory. Never fetch papers or grant permission."""

from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
import time
from xml.etree import ElementTree

import requests

ENDPOINT = "https://oaipmh.arxiv.org/oai"
OAI = "{http://www.openarchives.org/OAI/2.0/}"
RAW = "{http://arxiv.org/OAI/arXivRaw/}"
CAP = 6 * 1024**2


def band(uri):
    url = uri.removeprefix("https://").removeprefix("http://")
    if not uri or "/by-nc" in url or "/by-nd/" in url:
        return "RED"
    if re.fullmatch(
        r"creativecommons\.org/(publicdomain/zero/1\.0|licenses/by/4\.0)/?", url
    ) and uri.startswith(("https://", "http://")):
        return "GREEN-candidate"
    return "YELLOW"


def parse(data):
    if len(data) > CAP or b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("unsupported XML")
    root = ElementTree.fromstring(data)
    records = root.find(OAI + "ListRecords")
    if (
        root.tag != OAI + "OAI-PMH"
        or root.find(OAI + "error") is not None
        or records is None
    ):
        raise ValueError("invalid or expired response")
    rows = []
    for item in records.findall(OAI + "record"):
        header = item.find(OAI + "header")
        if header is None:
            raise ValueError("missing header")
        row = dict(
            id=header.findtext(OAI + "identifier"),
            modified=header.findtext(OAI + "datestamp"),
            uses=[],
            deleted=header.get("status") == "deleted",
        )
        if not row["id"] or not row["modified"]:
            raise ValueError("incomplete identity")
        if not row["deleted"]:
            x = item.find(OAI + "metadata/" + RAW + "arXivRaw")
            if x is None or row["id"] != "oai:arXiv.org:" + str(x.findtext(RAW + "id")):
                raise ValueError("metadata mismatch")
            versions = [
                dict(version=v.get("version"), date=v.findtext(RAW + "date"))
                for v in x.findall(RAW + "version")
            ]
            license_uri = x.findtext(RAW + "license") or ""
            row.update(
                versions=versions,
                authors=x.findtext(RAW + "authors"),
                categories=(x.findtext(RAW + "categories") or "").split(),
                license_uri=license_uri,
                band=band(license_uri),
            )
            if (
                not row["authors"]
                or not versions
                or any(not v["date"] or not v["version"] for v in versions)
            ):
                row["band"] = "YELLOW" if row["band"] != "RED" else "RED"
        rows.append(row)
    return rows, records.findtext(OAI + "resumptionToken") or ""


def harvest(folder: Path, start: str, end: str, limit=5):
    """Single serial caller, one immutable page per request, replay already cached pages."""
    if (
        not 1 <= limit <= 5
        or not 0 <= (date.fromisoformat(end) - date.fromisoformat(start)).days <= 6
    ):
        raise ValueError("inventory budget")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    params = {
        "verb": "ListRecords",
        "metadataPrefix": "arXivRaw",
        "set": "math",
        "from": start,
        "until": end,
    }
    for _ in range(limit):
        key = sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()
        path = folder / (key + ".xml")
        if not path.exists():
            time.sleep(4)
            with requests.get(
                ENDPOINT,
                params=params,
                stream=True,
                timeout=45,
                allow_redirects=False,
                headers={"Accept-Encoding": "identity"},
            ) as response:
                if response.status_code != 200:
                    raise ValueError(f"OAI stopped ({response.status_code})")
                data = response.raw.read(CAP + 1)
            parse(data)
            tmp = path.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(path)
        data = path.read_bytes()
        rows, token = parse(data)
        yield dict(
            request=params,
            sha256=sha256(data).hexdigest(),
            rows=rows,
            continuation=token,
        )
        if not token:
            break
        params = dict(verb="ListRecords", resumptionToken=token)
