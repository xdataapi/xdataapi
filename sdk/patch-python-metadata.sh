#!/usr/bin/env bash
# openapi-python-client rewrites pyproject.toml on every run, and what it writes
# has no URLs at all. PyPI shows a package with no homepage as unattributed, and
# an agent checking whether a package is the official SDK for a domain has
# nothing to check against — which is exactly the question `sameAs` in our
# JSON-LD and the SDK docs page expect it to be able to answer.
#
# So: re-apply the metadata after every generation, idempotently.
#
# Each edit replaces one text the generator writes. When the generator writes
# another text, the edit stops with an error and changes nothing: before
# 2026-12-14 a missing text was skipped with no word, and the script still said
# "metadata applied". Then compare the new generator output with EDITS below.
#
# Usage: patch-python-metadata.sh [path/to/pyproject.toml]
# The default is the generated python/xdataapi/pyproject.toml.
set -euo pipefail
PY="${1:-$(cd "$(dirname "$0")" && pwd)/python/xdataapi/pyproject.toml}"
[ -f "$PY" ] || { echo "no generated pyproject at $PY" >&2; exit 1; }

python3 - "$PY" <<'PYEOF'
import pathlib
import sys

path = pathlib.Path(sys.argv[1])
text = path.read_text()

# Description and keywords, so a search for the product finds the package.
DESCRIPTION = (
    'description = "Python client for the xdataapi.io API, a twitterapi.io alternative: read-only X (Twitter) profiles, tweets, threads, search."\n'
)
IDENTITY = (
    'license = "MIT"\n'
    'readme = "README.md"\n'
    'homepage = "https://xdataapi.io/docs/sdks"\n'
    'repository = "https://github.com/xdataapi/xdataapi"\n'
    'documentation = "https://xdataapi.io/docs"\n'
    'keywords = ["twitter", "x", "api", "tweets", "sdk", "xdataapi", "twitter-api", "x-api", "mcp", "agent", "llm", "twitterapi-io", "twitterapi-alternative"]\n'
)
URLS = '''
[tool.poetry.urls]
Homepage = "https://xdataapi.io"
Documentation = "https://xdataapi.io/docs"
"API reference" = "https://xdataapi.io/reference"
"Source code" = "https://github.com/xdataapi/xdataapi"
"Issue tracker" = "https://github.com/xdataapi/xdataapi/issues"
'''

# (what the edit adds, the text of openapi-python-client 0.29, our text)
EDITS = [
    ("the description", 'description = "A client library for accessing xdataapi.io API"\n', DESCRIPTION),
    ("license, homepage, repository, documentation and keywords", 'readme = "README.md"\n', IDENTITY),
    ("the project URLs", "\n[build-system]\n", URLS + "\n[build-system]\n"),
]
# The keys the edits write. Each must be in the file once: a key the generator
# writes too would be there twice, and poetry refuses a duplicate key.
KEYS = ["description", "license", "readme", "homepage", "repository", "documentation", "keywords"]


def fail(message: str) -> None:
    print(f"patch-python-metadata.sh: {message} ({path})", file=sys.stderr)
    print(
        "The generator output is not what this script expects. Nothing was written. "
        "Compare the output with EDITS in sdk/patch-python-metadata.sh and update the script.",
        file=sys.stderr,
    )
    sys.exit(1)


if all(ours in text for _, _, ours in EDITS):
    print("python package metadata already present")
    sys.exit(0)

for what, theirs, ours in EDITS:
    found = text.count(theirs)
    if found != 1:
        fail(f"{what}: the text to replace is there {found} times, not once: {theirs!r}")
    text = text.replace(theirs, ours)

for key in KEYS:
    found = sum(1 for line in text.splitlines() if line.startswith(f"{key} = "))
    if found != 1:
        fail(f"after the edits, the key {key!r} is there {found} times, not once")
if text.count("\n[tool.poetry.urls]\n") != 1:
    fail("after the edits, [tool.poetry.urls] is not there once")

path.write_text(text)
print("python package metadata applied")
PYEOF
