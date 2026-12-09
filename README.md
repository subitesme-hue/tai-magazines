# T&I News magazines

Public PDFs behind the T&I News flipbooks on heyzine.com.
Each file keeps a fixed path, so its flipbook keeps the same link when a new edition replaces it.

* gitex-2026/exhibitor-guide.pdf : The Exhibitor Guide, GITEX GLOBAL 2026
* gitex-2026/coverage-edition.pdf : The Coverage Edition, GITEX GLOBAL 2026

## Rebuilding (gitex-2026/src)

1. Refresh coverage.json (posts in the Gitex 2026 category plus the GITEX newsroom feed) and set EDITION in build.py.
2. `python3 build.py coverage` and `python3 build.py guide` (needs Playwright with Chrome), then copy out/*.pdf to gitex-2026/.
3. Push, then reconvert the same raw URL in Heyzine with replace on: the flipbook keeps its link.
