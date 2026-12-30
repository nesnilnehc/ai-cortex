---
artifact_type: backlog-item
created_by: capture-work-items
lifecycle: living
type: bug
date: 2026-12-29
status: done
priority: unset
severity: major
---

# Website source links and cache keys disagree with the catalogue manifest

## Description

Readers following source links can reach an older revision of the catalogue.
Reusing an older cache key may also leave browsers serving outdated assets.
Two blocking website checks failed on `bc13285e`, which determined the
severity assessment.

## Steps to reproduce

1. Use the repository at `bc13285e` without local changes.
2. Run `python3 -B -m unittest discover -s tests/website -p test_explorer.py -v`.
3. Compare the failing references with the
   [source manifest](../../../website/explore/source-manifest.json).

## Expected and observed results

The [Explorer tests](../../../tests/website/test_explorer.py) ran six cases.
Four passed and two failed.

| Check | Expected from the manifest | Observed |
| --- | --- | --- |
| Homepage source links | `assetsRevision` beginning with `2ab4b19` | Links in `website/index.html` still point to `19cf682` |
| Runtime asset URLs | `cacheKey` of `skill-catalog-20261225-2ab4b19-integrate-branches` | The stylesheet URL uses `skill-catalog-20261208-19cf682-relations` |

## Local verification

The fix aligns six directory links and 100 resource URLs with the existing
manifest. The Explorer tests now check static links independently of local
Skill hashes and cover the dynamic request for `skill-provenance.json`.

With only the website and test changes applied to `bc13285e`, all 20 Python
and 60 Node website tests passed. The index check verified all 80 Skills.
Local Chrome sessions with the previous assets cached loaded the new URLs
on an English desktop and an emulated Chinese phone. Source links also
matched the pinned revision on all four pages with JavaScript disabled.
These results cover the local fix only. No publication was performed.
