import json
import socket
import time

import pytest

from lean_corpus.common import file_hash, read_json, write_json
from lean_corpus.track_e import portable_worker


FIXTURE = '''
import hashlib, json, os, sys
from pathlib import Path
p = Path(os.environ['TRACK_E_TASK_DIR'])
assert p == Path.cwd()
assert os.environ['OMP_NUM_THREADS'] == '1'
if sys.argv[1] == 'fail':
    sys.exit(2)
if sys.argv[1] == 'slow':
    import time
    time.sleep(10)
if sys.argv[1] == 'invalid':
    (p / 'result.json').write_text('{}')
    sys.exit(0)
(p / 'data').write_bytes(b'fixture')
(p / 'result.json').write_text(json.dumps({'files': {'data': hashlib.sha256(b'fixture').hexdigest()}, 'uses': [], 'training_authorization': False}))
'''


def setup(tmp_path, tasks):
    root = tmp_path / 'private'
    root.mkdir(mode=0o700)
    code = tmp_path / 'code'
    code.mkdir()
    script = code / 'fixture.py'
    script.write_text(FIXTURE)
    (root / 'input').write_text('fixture input')
    end = int(time.time()) + 60
    plan = dict(schema=portable_worker.SCHEMA, expires_utc=end, uses=[], training_authorization=False,
                host_pattern=socket.gethostname().split('.')[0], tasks=[])
    for name, action, parents, seconds in tasks:
        plan['tasks'].append(dict(id=name, script='fixture.py', script_sha256=file_hash(script), args=[action],
                                  threads=1, seconds=seconds, deadline_utc=end, parents=parents,
                                  inputs={'input': file_hash(root / 'input')}))
    manifest = root / 'plan.json'
    write_json(manifest, plan)
    return root, code, manifest, file_hash(manifest)


def test_dependency_and_idempotent_readback(tmp_path):
    args = setup(tmp_path, [('parent', 'ok', [], 15), ('child', 'ok', ['parent'], 15)])
    root, _, _, pin = args
    assert portable_worker.run(*args, 1, cpus=1) == 'waiting'
    assert portable_worker.run(*args, 0, cpus=1) == 'done'
    assert portable_worker.run(*args, 0, cpus=1) == 'done'
    assert portable_worker.run(*args, 1, cpus=1) == 'done'
    shard = root / 'runs' / pin / 'parent'
    assert len(list(shard.glob('attempt-*'))) == 1
    receipt = read_json(shard / 'done.json')
    assert receipt['training_authorization'] is False
    (shard / 'attempt-001/data').write_text('corrupt')
    with pytest.raises(ValueError, match='checksum mismatch'):
        portable_worker.run(*args, 0, cpus=1)


def test_stop_drift_and_failed_attempts(tmp_path):
    args = setup(tmp_path, [('fail', 'fail', [], 15), ('invalid', 'invalid', [], 15), ('slow', 'slow', [], 1)])
    root, _, manifest, pin = args
    stop = root / 'STOP'
    stop.touch()
    assert portable_worker.run(*args, 0, cpus=1) == 'stopped'
    stop.unlink()
    with pytest.raises(ValueError, match='manifest drift'):
        portable_worker.run(root, args[1], manifest, '0' * 64, 0, cpus=1)
    assert portable_worker.run(*args, 0, cpus=1) == 'held'
    assert portable_worker.run(*args, 1, cpus=1) == 'held'
    assert portable_worker.run(*args, 2, cpus=1) == 'held'
    assert portable_worker.run(*args, 2, cpus=1, resume=True) == 'expired'
    shard = root / 'runs' / pin / 'slow'
    receipt = read_json(shard / 'attempt-001/receipt.json')
    assert receipt['reason'] == 'timeout'
    assert not (shard / 'done.json').exists()
    assert len(list(shard.glob('attempt-*'))) == 1


def test_inputs_and_resource_limits(tmp_path):
    args = setup(tmp_path, [('parent', 'ok', [], 15)])
    with pytest.raises(ValueError, match='CPU allocation'):
        portable_worker.run(*args, 0, cpus=0)
    (args[0] / 'input').write_text('drift')
    with pytest.raises(ValueError, match='checksum mismatch'):
        portable_worker.run(*args, 0, cpus=1)
