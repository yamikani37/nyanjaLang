# NyanjaLang: notes for Claude Code

A small programming language with Nyanja keywords, with a CLI and a web IDE at https://nylang.iamyami.com (Cloudflare Python Worker). It's a learn-together project for beginner contributors, so keep code readable and explained.

## Repo map

- `src/nyanja/lexer.py`: tokenizer. `KEYWORDS` (word → token type), `GLOSSES` (word → English) and `IMPLEMENTED` (which keywords work). Tokens carry `line` and `col`.
- `src/nyanja/parser.py`: recursive descent with precedence. The grammar is in the module docstring. Every node has `.line`.
- `src/nyanja/interpreter.py`: tree-walker. `max_steps` (default 1,000,000), `max_depth` (100). Blocks share scope; functions get a local scope over globals.
- `src/nyanja/runtime.py`: `run(code) -> RunResult(output, errors, line, ms)`. Caps output at 64 KB. Never raises for user-code mistakes.
- `src/nyanja/errors.py`: `NyanjaError(ny, en, line)`, the only error users see.
- `src/nyanja/cli.py`: the `nyanja` command (no step or output limits).
- `src/api.py`: Flask app. Web step limit = the `MAX_STEPS` var (wrangler.toml, default 2000 for the free plan's 10 ms CPU limit). `POST /api/run` (JSON `{code}` → `{output, errors, line, ms}`, 200 even when user code fails, 400 for bad requests or more than 20 KB). `GET /api/keywords`.
- `src/worker.py`: `Default = wsgi.entrypoint(app)`.
- `public/`: the IDE (`index.html`, `app.js`, `style.css`), the Learn page (`learn.html`, `learn.js`, `learn.css`, served at `/learn`), `highlight.js` (shared highlighter and share-link helpers), `examples/*.ny` plus `examples/index.json`, and `404.html`.
- The "Yopangidwa ndi Yami" credit always links to https://iamyami.com.
- `tests/`: pytest. `tests/golden/<name>.out` is the expected output of each `public/examples/<name>.ny`.
- `docs/ISSUES.md`: draft issues for contributors. `learn/`: contributors' learning notes.

## Commands

```bash
uv sync                          # install
uv run pytest                    # tests (must pass)
uv run nyanja public/examples/moni.ny
uv run pywrangler dev            # IDE + API at http://localhost:8787
uv run pywrangler deploy         # manual deploy (normally GitHub Actions does it)
```

## Rules

- Default branch is `master`. Work on a branch and open a PR. Never push to `master` directly. Merging to `master` deploys (`.github/workflows/deploy.yml`).
- User-facing errors are always bilingual, Nyanja first: `NyanjaError("…", "…", line)`.
- A new keyword goes in `KEYWORDS` and `GLOSSES` (a test checks they match), and in `IMPLEMENTED` once it works. The IDE reads `/api/keywords`, so don't hard-code keyword lists in the frontend beyond the small fallback in `app.js`.
- A new example needs a `.ny` file, an entry in `index.json` and a golden `.out` file.
- Learn page examples are tested: each `<pre class="sample" data-example>` must print exactly its `<pre class="out" data-output>` within the web step limit (`tests/test_learn_page.py`). Don't reuse IDE class names like `.code` on the Learn page.
- Keep the web safety limits: the step counter, depth cap, output cap and 20 KB code cap. The Worker has a CPU limit, and these turn a hard kill into a friendly error.
- The IDE stays dependency-free: no framework, bundler or CDN libraries (Google Fonts is the only external request). Use real `<button>`/`<label>` elements, visible focus rings, `aria-live` output, text contrast of at least 4.5:1 and 44px touch targets on phones.
- Colours: bg `#14161A`, editor `#1B1E23`, output `#121418`, chrome `#181B20`, borders `#2A2E35`, text `#E6E3DC`, muted `#9EA3AB`, copper accent `#E0874A` with text `#1A120B` on it.
- Logo: the primary mark is one continuous stroke writing "ny", dark ink `#1A120B` on a copper rounded square (`public/brand/logo.svg`). The wordmark is Nyanja + copper **Lang**, set in Space Grotesk 700, and the tagline is "Kodi m'Chinyanja · Code in Nyanja". Ink (`logo-ink.svg`) and stroke-only (`logo-stroke.svg`) versions exist. The favicon uses a heavier stroke (7–8) for small sizes. Don't use the other logo directions (braces, speech bubble, cursor).
- `reference/` is local-only design material and is git-ignored. Never commit it.
- Contributors are asked to write learning notes and avoid heavy AI use (CONTRIBUTING.md), so keep code approachable.
