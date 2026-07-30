# Wiki add-on glossary (retired from the core glossary)

These terms were removed from `docs/megaplan/glossary.md` when the wiki was
extracted in D-B7. They describe the add-on only and are kept here for
traceability.

| Term | Definition | Canonical example | Common confusions | Category |
|------|------------|-------------------|-------------------|----------|
| AI wiki | The opt-in, machine-targeted doc store at `docs/megaplan/wiki/`. Derived and disposable. | `architecture/users.md` | Not a substitute for human docs — source docs and code always win on conflict. | Wiki |
| Source-wins | The rule that if the wiki disagrees with code or a source doc, the source wins and the wiki is stale. | "Re-ingest at `document (post)`." | Not "wiki is wrong" — the wiki is *allowed* to be stale; it's the agent's job to re-ingest. | Wiki |
| Wiki page | A file under `wiki/{architecture,contracts,decisions,notes}/<slug>.md` with strict YAML frontmatter. | `architecture/users.md` | A page is one of four types: architecture, contract, decision, notes. | Wiki |
| Decision digest | A wiki page that is a search-optimized stub linking to a canonical ADR. | `decisions/A-B3.md` → `ADR-003` | Not a restatement — digests only link, never restate the rationale. | Wiki |
| Manifest | `_meta/manifest.json` — the deterministic per-B-item ingestion record. | `{"items": {"A-B1": {"touched_files": [...]}}}` | Not authored prose — manifest is pure bookkeeping. | Wiki |
| Touched files | The list of files changed for a B-item, recorded in the manifest. | `["src/users/service.py"]` | Computed by git; excludes `wiki/`, `SPEC.md`, `__pycache__/`. | Wiki |
| Wiki-Impact | The B-item metadata field declaring whether the item changes the wiki. | `Wiki-Impact: none` | Not a status — it's a waiver. `none` is the escape hatch from Layer 3's ingestion record. | Wiki |
| Module slug | A deterministic string derived from a file path that names the module a file belongs to. | `src/users/service.py` → `users` | Not a file path — slugs group files into a single wiki page. | Wiki |
| Wiki page suggestion | A deterministic `(wiki_relpath, [h2_anchors])` tuple computed from touched files. | `["architecture/users.md", ["Responsibility", "Boundaries"]]` | Not an agent decision — the suggestion is reproducible; the agent decides what to *do* with it. | Wiki |
| Deterministic suggestion | The half of Layer 3 ingestion that is pure code: file-to-slug, slug-to-page, manifest bookkeeping. | `suggest_pages()` in `_wiki_map.py` | Has no judgment. Re-runs are idempotent. | Wiki |
| Authored decision | The half of Layer 3 ingestion that is agent-owned: which wiki pages to patch and what to write. | `manifest.items[id].pages` | Not a script's job — the agent owns the call. | Wiki |
| Waived rate | The fraction of B-items in a cycle that set `Wiki-Impact: none`. | "3/12 (25%) waived" | Advisory-only, not a threshold. The methodology warns against treating the rate as a quality gate. | Wiki |
| Freshness lag | The number of commits between `manifest.items[id].updated_at_commit` and HEAD. | "5 of 9 items > 3 commits behind" | Advisory — surfaces stale wiki ingestion, not blocks it. | Wiki |
