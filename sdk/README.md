# SDKs

Both packages are generated from `../openapi.yaml`; nothing in them is written by hand except the small
wrapper in `typescript/src/index.ts` and the READMEs. Run `./generate.sh` after an API change. The wrapper
lists each operation by hand: when `openapi.yaml` gets a new operation, the build fails until it is in the list.

Python has more hand-written files. `python/templates/str_enum.py.jinja` replaces the generator's enum
template, so that an enum keeps a value this release does not know (an error code the API added later)
instead of raising `ValueError`. `python/check_error_codes.py` checks that, and `generate.sh` runs it.
`python/templates/endpoint_module.py.jinja` replaces the generator's endpoint template, so that an error
status with a body that is not an `Error` (Caddy's own 502 has no body) gives `None`, or `UnexpectedStatus`
with `raise_on_unexpected_status=True`, instead of raising `JSONDecodeError`. `python/check_readme.py` checks
that. Both templates are copies of the generator's 0.29 files with one change: compare them with the new
originals when `generate.sh` takes a new generator version.

`typescript/` stays on TypeScript 6. The generator, `@hey-api/openapi-ts` 0.99.0, writes the code with the
compiler API of TypeScript 5 and 6, and TypeScript 7 has no such API. With 7, `pnpm generate` stops with
`Cannot read properties of undefined (reading 'AnyKeyword')`, and so do `generate.sh` and `npm publish` (its
`prepublishOnly` runs the generator). The SDK was on 7 from 2026-12-10 to 2026-12-14 and could not be
generated or published. Move to 7 only with a generator release that supports it.

`python/README.md` is the PyPI page of the Python package. The generator writes its own template README
into `python/xdataapi/` on each run, so `generate.sh` copies `python/README.md` over it: edit
`python/README.md`, never the copy. `python/check_readme.py` checks that the built wheel has it as its long
description, and runs each example in it against a fake API on 127.0.0.1. When you change an example,
change `BLOCKS` in that file too.

| Package | Registry | Path |
|---|---|---|
| `xdataapi` | npm | `typescript/` |
| `xdataapi` | PyPI | `python/xdataapi/` |

Publishing needs an npm and a PyPI account (`xdataapi` on both):
`cd typescript && npm publish --access public`, and `cd python/xdataapi && uv build && uv publish`.
