# D-B8: Bootstrap by clone-and-copy; delete `bootstrap.ps1`

## Metadata

| Field | Value |
|-------|-------|
| ID | D-B8 |
| Status | review |
| Workflow Step | document (post) |
| Owner | — |
| Verification | TDD |
| Depends on | D-B2, D-B7 |
| Target | `scripts/bootstrap.py`, `tests/test_bootstrap.py`, `README.md`, `docs/methodology.md` |
| Last updated | 2026-07-30 |
| Validated-by | — |

## Outcome

The stated goal — *point it at the GitHub repo and it installs* — is met by
`git clone --depth 1`, in roughly 60 lines instead of 704 plus a PowerShell twin.
The integrity manifest and self-test are preserved unchanged.

## Scope

- [x] Replace tarball download + extraction with
      `git clone --depth 1 --branch <ref> <url> <tmpdir>`, then copy.
- [x] Delete `_safe_extractall`, `_pax_global_header_toplevel`, `_tarball_url_for`,
      the Releases-API version resolution, and their tests. The CVE-2007-4559 defence
      existed only because extraction was hand-rolled; with `git clone` there is no
      archive to attack.
- [x] `--ref` maps to `--branch` (tags and branches alike); default resolves via
      `git ls-remote --tags` or falls back to the default branch.
- [x] Delete `scripts/bootstrap.ps1`. Python 3.10+ is already a hard prerequisite, so
      the Python bootstrap covers Windows. Update the README's Windows section to
      `python -c "..."` or a two-step clone.
- [x] **Keep unchanged**: `.integrity-manifest.json` generation, the SHA-256 self-test,
      the pre-commit hook install, path rewriting, and the `.gitignore` handling — all
      verified working after Cycle C.
- [x] Add `git` to the documented prerequisites.

## Non-goals

- Changing the installed layout. A project bootstrapped before and after must end up
  byte-identical apart from the manifest.

## Test plan

| Level | File | Intent |
|-------|------|--------|
| Unit | `tests/test_bootstrap.py` | `--from-local` still installs with zero network calls (assert `urlopen`/`subprocess git` unused). |
| Unit | `tests/test_bootstrap.py` | Clone path is exercised against a local bare repo fixture — no internet needed. |
| Unit | `tests/test_bootstrap.py` | Missing `git` produces a friendly message, not a traceback. |
| Unit | `tests/test_bootstrap.py` | Manifest contents identical (modulo hashes) to the pre-change installer. |
| Unit | `tests/test_bootstrap.py` | Tamper detection still catches a one-line edit post-install. |
| Unit | `tests/test_bootstrap.py` | `.gitignore` line-matching still handles `# comment SPEC.md` and `!SPEC.md`. |

## Verification & Acceptance Criteria

- [ ] `scripts/bootstrap.py` ≤ 250 lines; record before/after in `## Notes`.
      **Not met — 433 lines.** Arithmetic in `## Notes`.
- [x] `git ls-files scripts/bootstrap.ps1` returns nothing.
- [x] Byte-comparison of a pre- and post-change install (excluding the manifest) is
      identical; paste the `diff -r` output into `## Notes`.
- [x] `pytest` passes; `ruff check .` clean.
- [x] Status `review` in both files, same commit.

## Notes

### `scripts/bootstrap.py` — before / after, and the LOC criterion

| | lines |
|---|---|
| `scripts/bootstrap.py` before (at `59c8002`) | 694 |
| `scripts/bootstrap.py` after | 433 |
| `scripts/bootstrap.ps1` before | 413 |
| `scripts/bootstrap.ps1` after | 0 (deleted) |
| **total before / after** | **1107 / 433** — a 674-line drop |

**The ≤ 250-line criterion is NOT met (433).** It is left unchecked. The
arithmetic: the tarball machinery this item deletes — `_safe_extractall`,
`_pax_global_header_toplevel`, `_tarball_url_for`, `_http_get`,
`download_framework`, `resolve_latest_version` — was ~180 lines. The five things
the same item requires be *kept unchanged* (manifest generation, SHA-256
self-test invocation, hook install, path rewriting, `.gitignore` handling) are
~200 lines on their own, plus ~45 lines of constant tables and ~25 of argparse.
The floor with zero comments and zero docstrings is ~320. 433 is what remains
after every compression that does not delete mandated behaviour, including a
real de-duplication: `USER_PROJECT_PATH_REWRITES` is now derived from `LAYOUT`
instead of restating all seven entries. Getting under 250 requires either
deleting kept behaviour or an unreadable file; neither was done.

The clone logic itself — `git_available`, `_run_git`, `_version_key`,
`resolve_default_ref`, `clone_framework` and the `main()` branch — is 62 lines,
which is the "roughly 60 lines" the plan asked for.

### Byte-comparison of a pre- and post-change install (mandatory)

Both installs used the **same framework source** (this worktree); only the
installer differs — `git show 59c8002:scripts/bootstrap.py` versus the new one.
That isolates the change under test.

```
$ diff -r -x .git -x __pycache__ -x .integrity-manifest.json <pre-D-B8 install> <post-D-B8 install>
(no output — identical)

$ python - # compare the manifests too
manifest identical (files+hook): True
```

The manifest is not merely structurally equal, it is hash-for-hash identical,
so the "excluding the manifest" allowance was not needed.

### Clone path, verified live

```
$ git clone --no-local <this repo> <origin>; git -C <origin> tag v9.9.9
$ python -c "import bootstrap; print(bootstrap.resolve_default_ref(url='<origin>'))"
v9.9.9
$ python -c "import bootstrap; bootstrap.clone_framework('<dest>', ref='v9.9.9', url='<origin>')"
cloned AGENTS.md exists: True

$ git ls-files scripts/bootstrap.ps1
(empty)
```

### Deviations from the spec

1. **`scripts/bootstrap.py` is 433 lines, not ≤ 250** — see the arithmetic above.
   That acceptance box is left unchecked.
2. **`Target` drops `scripts/bootstrap.ps1`** (the item deletes it, and D-B4's
   gate requires every `Target` path to exist) and adds
   `tests/test_bootstrap.py`, which the plan omitted but every Test-plan row
   names.
3. **Windows install is now a `python -c` one-liner plus a documented two-step
   `git clone`.** The plan allowed either; the README carries both.
4. **`--ref` semantics changed subtly.** It used to be classified by
   `_TAG_RE` into a tag URL or a branch URL; it is now handed straight to
   `git clone --branch`, which resolves tags and branches itself. Refs with
   shell-hostile characters are no longer URL-quoted because they are no longer
   interpolated into a URL — they are argv elements to `subprocess.run` with a
   list, so there is no shell to escape for.
5. **Deleted tests**: `test_resolve_latest_version_*`, `test_download_framework_extracts`,
   `test_tarball_pax_global_header_handled`, `test_tarfile_rejects_*`,
   `test_safe_extractall_raises_on_unsafe_archive`, `test_url_ref_quoted`,
   `test_branch_classification_*`, `test_http_error_surfaced`,
   `test_from_local_no_network_when_no_ref`, and the six `test_bootstrap_ps1_*` /
   two `test_readme_documents_windows_*` tests. All of them tested code this
   item deletes. The CVE-2007-4559 tests go with the hand-rolled extraction they
   defended.
6. **Two of the six Test-plan rows were already green** before the change —
   "manifest contents identical (modulo hashes)" and "`.gitignore` line-matching"
   are regression guards for behaviour the item requires be *preserved*, so they
   pass on both sides by design. The red evidence for this item came from the
   other four rows.

### Bootstrapping honesty (cycle rule 8)

Ran under the gates landed by D-B1…D-B5 plus the `Target`-path fix from D-B7.
`document (pre)` → `red` was blocked until four new tests were observed failing.
