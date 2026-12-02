# SDKs

Both packages are generated from `../openapi.yaml`; nothing in them is written by hand except the small
wrapper in `typescript/src/index.ts` and the READMEs. Run `./generate.sh` after an API change.

Python has two more hand-written files. `python/templates/str_enum.py.jinja` replaces the generator's enum
template, so that an enum keeps a value this release does not know (an error code the API added later)
instead of raising `ValueError`. `python/check_error_codes.py` checks that, and `generate.sh` runs it.

| Package | Registry | Path |
|---|---|---|
| `xdataapi` | npm | `typescript/` |
| `xdataapi` | PyPI | `python/xdataapi/` |

Publishing needs an npm and a PyPI account (`xdataapi` on both):
`cd typescript && npm publish --access public`, and `cd python/xdataapi && uv build && uv publish`.
