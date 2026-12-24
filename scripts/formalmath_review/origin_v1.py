"""Offline attribution inventory. No grant is implied by a header or by missing signals."""
import argparse
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

from batch_v1 import compact, need, parse, seal, sha


class Repository:
    def __init__(self, tree, revision, license_sha, cache):
        self.tree = tree.resolve()
        self.cache = cache
        self.revision = revision
        need(re.fullmatch('[a-f0-9]{40}', revision), 'revision')
        need(self.git('rev-parse', '--show-toplevel').decode().strip() == str(self.tree), 'root')
        listing = self.git('ls-tree','--name-only','-z',revision).split(b'\0')
        need(self.git('rev-parse',revision+'^{commit}').decode().strip()==revision, 'commit')
        license_bytes = self.git('cat-file','blob',revision+':LICENSE')
        need(sha(license_bytes)==license_sha, 'license')
        self.repo = dict(schema='ribeiro-origin-v1',revision=revision,license_sha256=license_sha,
                         tree=self.git('rev-parse',revision+'^{tree}').decode().strip(),
                         root_notices=[n.decode() for n in listing if n.lower().startswith(
                             (b'license',b'notice',b'authors',b'copying'))])
        self.repository_key = sha(compact(self.repo))
        self.memo = {}

    def git(self,*args):
        return subprocess.check_output(['git','--no-replace-objects','-C',str(self.tree),*args],
            env=dict(PATH='/usr/bin:/bin',GIT_ALLOW_PROTOCOL='',GIT_NO_LAZY_FETCH='1',
                     GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null'),timeout=10)

    def inspect(self, path, expected):
        parts = PurePosixPath(path)
        need(parts.as_posix()==path and '..' not in parts.parts and path.startswith('Mathlib/')
             and path.endswith('.lean') and re.fullmatch('[a-f0-9]{64}',expected), 'path')
        key = sha(compact([self.repository_key,path,expected,sha(Path(__file__).read_bytes())]))
        if key in self.memo:
            return self.memo[key]
        file = self.cache/(key+'.json')
        if file.exists():
            report = parse(file.read_bytes())
            need(report['key']==key and report['source']==expected and report['path']==path
                 and report['repo']==self.repo and report['eligible'] is False, 'cache')
        else:
            raw = self.git('cat-file','blob',self.revision+':'+path)
            need(sha(raw)==expected, 'source')
            header = re.match(rb'\s*/-.*?-/',raw,re.S)
            head = header.group() if header else b''
            signals = {
                'missing_copyright': b'Copyright' not in head,
                'missing_attribution': b'Authors:' not in head,
                'missing_apache_header': b'Apache 2.0' not in head,
                'possible_imported_origin': bool(re.search(rb'(?i)derived from|adapted from|ported from|copied from|based on',raw)),
                'restriction_review': bool(re.search(rb'(?i)no[- ]ai|do not train|non[- ]commercial|no machine learning|no derivatives',raw)),
            }
            report = dict(key=key,repo=self.repo,path=path,source=expected,header_sha256=sha(head),
                          header_bytes=len(head),flags=sorted(k for k,v in signals.items() if v),
                          eligible=False,role='pending',release=False)
            seal(file,report)
        self.memo[key] = report
        return report


def review_key(evidence, policy, role, dependencies, withdrawals):
    """Only exact, reviewed closures may be looked up by this key."""
    need(role in ('training','retrieval','tokenizer','redistribution'), 'role')
    need(all(re.fullmatch('[a-f0-9]{64}',x) for x in [evidence,policy,withdrawals,*dependencies]), 'digest')
    return sha(compact(['ribeiro-review-cache-v1',evidence,policy,role,sorted(set(dependencies)),withdrawals]))


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('tree',type=Path)
    cli.add_argument('revision')
    cli.add_argument('license_sha')
    cli.add_argument('cache',type=Path)
    cli.add_argument('plan',type=Path)
    cli.add_argument('pin')
    cli.add_argument('--stop',type=Path,action='append',required=True)
    a = cli.parse_args()
    def guard():
        need(not any(os.path.lexists(p) for p in a.stop),'STOP')
    guard()
    data = a.plan.read_bytes()
    need(sha(data)==a.pin,'plan')
    a.cache.mkdir(mode=0o700,exist_ok=True)
    repo = Repository(a.tree,a.revision,a.license_sha,a.cache)
    for item in parse(data)['items']:
        guard()
        key = item['key']
        need(re.fullmatch('[a-f0-9]{64}',key),'key')
        raw = (a.plan.parent/key/'binding.json').read_bytes()
        need(sha(raw)==key,'binding')
        b = parse(raw)
        need(a.revision in b['target']['version'], 'revision')
        receipt = repo.inspect(b['module_path'],b['source_sha256'])
        print(compact(dict(parent=key,source_review=receipt['key'],flags=receipt['flags'],
                           role='pending',eligible=False)).decode())
