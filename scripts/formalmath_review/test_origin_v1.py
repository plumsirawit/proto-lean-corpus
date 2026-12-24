"""Small invented provenance fixtures, restricted to disposable local objects."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from origin_v1 import Repository, review_key, sha


class OriginControls(unittest.TestCase):
    def test_pinned_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tree = root/'repo'
            cache = root/'cache'
            cache.mkdir()
            def git(*args):
                return subprocess.check_output(['git','-C',str(tree),*args])
            tree.mkdir()
            git('init','-q')
            folder = tree/'Mathlib'
            folder.mkdir()
            data = b'/- Copyright Invented. Apache 2.0. Authors: Test -/\n-- Adapted from a synthetic example'
            (folder/'Synthetic.lean').write_bytes(data)
            (tree/'LICENSE').write_bytes(b'invented control')
            git('add','--','LICENSE','Mathlib/Synthetic.lean')
            git('-c','user.name=Codex','-c','user.email=codex@users.noreply.github.com',
                '-c','commit.gpgsign=false','commit','-qm','synthetic')
            rev = git('rev-parse','HEAD').decode().strip()
            (folder/'Synthetic.lean').write_bytes(b'unrelated working copy')
            repo = Repository(tree,rev,sha(b'invented control'),cache)
            result = repo.inspect('Mathlib/Synthetic.lean',sha(data))
            self.assertEqual(result['flags'],['possible_imported_origin'])
            self.assertFalse(result['eligible'])
            with self.assertRaisesRegex(ValueError,'source'):
                repo.inspect('Mathlib/Synthetic.lean',sha(b'unrelated working copy'))
            with self.assertRaisesRegex(ValueError,'license'):
                Repository(tree,rev,sha(b'changed'),cache)
            self.assertEqual(len(list(cache.iterdir())),1)

    def test_scope(self):
        a,b,c,d = [sha(bytes([i])) for i in range(4)]
        key = review_key(a,b,'training',[c,d],a)
        self.assertEqual(key,review_key(a,b,'training',[d,c,c],a))
        for args in [(b,b,'training',[c,d],a),(a,c,'training',[c,d],a),
                     (a,b,'retrieval',[c,d],a),(a,b,'training',[c],a),
                     (a,b,'training',[c,d],b)]:
            self.assertNotEqual(key,review_key(*args))


if __name__ == '__main__':
    unittest.main()
