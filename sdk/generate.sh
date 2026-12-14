#!/usr/bin/env bash
# Regenerate both SDKs from openapi.yaml. Run after every API change; commit the output.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
echo "== typescript"
# The generator needs TypeScript 6: with TypeScript 7 it stops on 'AnyKeyword'. See README.md.
(cd "$HERE/typescript" && pnpm install --frozen-lockfile >/dev/null && rm -rf src/generated && pnpm generate >/dev/null && pnpm build >/dev/null)
echo "== python"
# The generator version is fixed. Without it `uv tool run` takes the newest one, and on 2026-11-14 that
# one changed the package's dependency from httpx to httpx2 in every file: a breaking change nobody asked for.
# templates/ replaces two generator templates. The enum template: an enum value that this release does not know
# (an error code the API added later) is kept, not a ValueError. In 0.4.0 the body of a `busy` 503 raised
# ValueError. The endpoint template: an error status with a body that is not an Error (Caddy's own 502 has no
# body) gives None or UnexpectedStatus, as an unlisted status does, not JSONDecodeError.
(cd "$HERE/python" && rm -rf xdataapi && uv tool run --from 'openapi-python-client==0.29.*' openapi-python-client generate \
  --path ../../openapi.yaml --config config.yaml --custom-template-path templates --output-path xdataapi --overwrite >/dev/null)
# The generator also writes its template README.md (api.example.com, a Bearer token), and pyproject.toml
# makes that file the PyPI page: 0.5.0 went out with it. Put ours in its place. Edit python/README.md only.
cp "$HERE/python/README.md" "$HERE/python/xdataapi/README.md"
# The generator rewrites pyproject.toml every time and writes no URLs; put the
# package's identity back before it is built, or PyPI publishes an SDK that
# cannot be tied to the domain it is the SDK for.
"$HERE/patch-python-metadata.sh"
(cd "$HERE/python/xdataapi" && rm -rf dist && uv build >/dev/null 2>&1)
# Parse `busy`, `owner_only` and a code no release lists, through the real parse path. It fails if
# templates/ no longer applies, for example after a change of the generator version.
uv run --no-project --quiet --python '>=3.11' --with "$HERE/python/xdataapi" python "$HERE/python/check_error_codes.py"
# The built wheel must carry python/README.md as its long description, and each example in it must run
# (against a fake API on 127.0.0.1: no key, no call to the real API).
uv run --no-project --quiet --python '>=3.11' --with "$HERE"/python/xdataapi/dist/*.whl python "$HERE/python/check_readme.py"
rm -rf "$HERE/python/xdataapi/dist"
echo "ok"
