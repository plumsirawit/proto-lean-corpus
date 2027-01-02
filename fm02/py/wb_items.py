"""Wave B items: one item per library module that compiles on 4.37.0-rc2 / 0c200c9b, with lock section 7 migration receipts.

usage: wb_items.py SRC_DIR PATCH_DIR RESULTS.tsv OUT_ITEMS.jsonl OUT_RECEIPTS.jsonl
SRC_DIR/<repo> are git checkouts at the pinned revisions with the private patches applied (working tree).
A module enters only if the probe compiled it unpatched-imports (`ok`).  migrated = working-tree bytes differ from HEAD.
The receipt binds upstream repo + revision + path + upstream sha256, the patch file sha256, and the migrated sha256.
Patch guard: a migrated file may not gain `sorry`, `admit` or `native_decide`, and its theorem/lemma statement lines must be
unchanged (checked on the diff: no removed or added line may start a `theorem`/`lemma`/`def` signature).
"""
import hashlib, json, os, re, subprocess, sys

src, pdir, results, out_items, out_rec = sys.argv[1:6]
REPOS = {'AddCombi': ('add-combi', 'https://github.com/leanprover-community/add-combi'),
         'apap': ('apap', 'https://github.com/YaelDillies/APAP'),
         'pfr': ('pfr', 'https://github.com/teorth/pfr')}
sha = lambda b: hashlib.sha256(b).hexdigest()
BAD = re.compile(r'\b(sorry|admit|native_decide)\b')
SIG = re.compile(r'^\s*(@\[[^\]]*\]\s*)?(private\s+|protected\s+|noncomputable\s+)*(theorem|lemma|def|abbrev|instance|structure|class)\b')


def git(r, *a, text=False):
    return subprocess.run(['git', '-C', os.path.join(src, r), *a], capture_output=True, check=True, text=text).stdout


status = {}
for l in open(results):
    repo, mod, st = l.rstrip('\n').split('\t')[:3]
    status[(repo, mod)] = st
patch_sha = {}
for r in REPOS:
    for f in sorted(os.listdir(os.path.join(pdir, r))) if os.path.isdir(os.path.join(pdir, r)) else []:
        patch_sha[r] = patch_sha.get(r, []) + [(f, sha(open(os.path.join(pdir, r, f), 'rb').read()))]
n = dict(items=0, migrated=0, excluded_not_ok=0, is_module=0)
with open(out_items, 'w') as fi, open(out_rec, 'w') as fr:
    for (repo, mod), st in sorted(status.items()):
        if st != 'ok':
            n['excluded_not_ok'] += 1; continue
        name, url = REPOS[repo]
        rev = git(repo, 'rev-parse', 'HEAD', text=True).strip()
        rel = mod.replace('.', '/') + '.lean'
        cur = open(os.path.join(src, repo, rel), 'rb').read()
        up = git(repo, 'show', f'HEAD:{rel}')
        migrated = cur != up
        mig = None
        if migrated:
            diff = git(repo, 'diff', 'HEAD', '--', rel, text=True)
            for dl in diff.splitlines():
                if dl[:1] in '+-' and not dl.startswith(('+++', '---')):
                    assert not (dl[0] == '+' and BAD.search(dl)), f'forbidden token added in {rel}: {dl[:120]}'
                    assert not SIG.match(dl[1:]), f'declaration signature line changed in {rel}: {dl[:120]}'
            mig = dict(migrated=True, upstream_url=url, upstream_revision=rev, path=rel, upstream_file_sha256=sha(up),
                       patches=patch_sha.get(repo, []), file_diff_sha256=sha(diff.encode()), migrated_file_sha256=sha(cur),
                       target='leanprover/lean4:v4.37.0-rc2 + mathlib 0c200c9b')
            fr.write(json.dumps(dict(module=mod, repo=name, **mig)) + '\n'); n['migrated'] += 1
        code = cur.decode('utf-8')
        head = re.sub(r'/-.*?-/', '', code, flags=re.S).lstrip()
        is_module = bool(re.match(r'module\b', head)); n['is_module'] += is_module
        fi.write(json.dumps(dict(id=f'waveb:{name}@{rev[:8]}:{mod}', code=code, module_name=mod, source=name,
                                 source_revision=rev, source_licence='Apache-2.0', source_file_sha256=sha(up), theorem=None,
                                 parent_id=None, family_id=None, norm_statement_sha256=None, family_method='none',
                                 pilot_set=name, migrated=migrated, is_module=is_module, migration=mig), ensure_ascii=False) + '\n')
        n['items'] += 1
print(json.dumps(n))
