import hashlib

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from lean_corpus.track_e import survey


def test_offline_ranges(tmp_path):
    buf = pa.BufferOutputStream()
    pq.write_table(
        pa.table(
            {
                "formal_statement": ["A", "A", "B"],
                "formal_proof": ["by x", "by x", "theorem z := by sorry"],
                "cot_proof": ["never read"] * 3,
                "prompt": ["never read"] * 3,
            }
        ),
        buf,
    )
    raw = buf.getvalue().to_pybytes()
    cols = pq.ParquetFile(pa.BufferReader(raw)).metadata.row_group(0)
    mid, end = [cols.column(i).dictionary_page_offset for i in (1, 2)]
    footer = len(raw) - 8 - int.from_bytes(raw[-8:-4], "little")
    lock = []
    oid = hashlib.sha256(raw).hexdigest()
    for start, stop in [(0, mid), (mid, end), (footer, len(raw))]:
        data = raw[start:stop]
        p = tmp_path / f"{oid}-{start}-{stop}"
        p.write_bytes(data)
        lock.append(
            [
                survey.OPROOFS,
                "f" * 40,
                "train.parquet",
                oid,
                start,
                stop,
                hashlib.sha256(data).hexdigest(),
            ]
        )
    stats = survey.profiles(survey.fetch(lock, tmp_path))
    assert stats["distinct_statement_body_pair"] == [2, 2, 2]
    assert stats["totals"]["admission_marker"] == 1
    assert stats["approved"] == 0
    p.write_bytes(b"x" * len(data))
    with pytest.raises(ValueError):
        survey.fetch(lock, tmp_path)
