# Release record for EVCycle 1.1.0

This file records the checks applied to the released v7 (software version 1.1.0) snapshot and the steps that remain for the maintainer.

## Completed for the 1.1.0 release

- [x] Author approved the v6 base snapshot and the staged v7 changes; the approved source was published by the author in <https://github.com/ProfMasih-IUST/EVCycle>.
- [x] Rightsholder supplied the authorized MIT `LICENSE` text (added when the public repository was created).
- [x] Release version `1.1.0` set in `pyproject.toml`, `CITATION.cff`, and `CHANGELOG.md`; no archive DOI is asserted.
- [x] Package installed and `pytest -q` passed (20 tests) on the release candidate.
- [x] `python examples/offline_example.py` and the uncertainty example run without credentials or network access; CSV/JSON schema, `synthetic_fixture` flag, and signed distance residual inspected.
- [x] No generated synthetic fixture is described as measured driving or benchmark evidence.
- [x] Repository metadata (`.gitignore`, license, citation file) added; no secrets committed.
- [x] All bibliographic references in the submission re-verified against CrossRef; every DOI resolves to the correct record.

## Remaining maintainer steps

- [ ] Create an annotated git tag `v1.1.0` on the exact released commit and record its full hash; never move or overwrite the tag.
- [ ] Optionally attach a GitHub Release to the tag and archive the same source snapshot on Zenodo; verify archive title, authors, version, license, and file contents against the repository, then record the DOI in `CITATION.cff` and the manuscript code-metadata table.
- [ ] Keep the manuscript's code-metadata table synchronized with any future release.
- [ ] After the manuscript is submitted to Editorial Manager, avoid force-pushing `main` or moving the `v1.1.0` tag; the commit-pinned snapshot URL in the manuscript must keep resolving to the exact released source.
