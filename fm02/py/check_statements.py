"""Sanity check of a package's statements.parquet (aggregates only). usage: check_statements.py PKG_DIR"""
import sys, pyarrow.parquet as pq, pyarrow.compute as pc
t = pq.read_table(sys.argv[1] + '/statements.parquet')
print(t.schema)
print(dict(rows=t.num_rows, fs_sha256_null=t.column('fs_sha256').null_count,
           with_local_defs=pc.sum(pc.greater(t.column('n_local_defs'), 0)).as_py(), placeholder_def=pc.sum(t.column('placeholder_def')).as_py(),
           vacuity_flagged=pc.sum(pc.greater(pc.list_value_length(t.column('vacuity_flags')), 0)).as_py()))
