<p align="center"><img src="public/brand/logo.svg" width="96" height="96" alt="NyanjaLang logo: one copper stroke writing n and y"></p>

<h1 align="center">NyanjaLang</h1>
<p align="center"><b>Kodi m'Chinyanja · Code in Nyanja</b></p>


**NyanjaLang** is a small programming language whose keywords are in Nyanja (Chinyanja). It's for people who want to learn to code in a language they speak, and for anyone curious how a programming language is built. It's small enough to read in an afternoon.

**Try it in your browser: [nylang.iamyami.com](https://nylang.iamyami.com)**. New to it? Start with the step-by-step guide at [nylang.iamyami.com/learn](https://nylang.iamyami.com/learn).

```nyanja
// Moni! Programu yanu yoyamba
nchito moni(dzina) {
    lembani "Moni, " + dzina;
}

moni("Yami");

x = 1;
pamene x < 4 {
    lembani x;
    x = x + 1;
}
```

```
Moni, Yami
1
2
3
```

---

## Phunzirani · Learn the language

| Nyanja | English | Example |
|---|---|---|
| `lembani` | print | `lembani "Moni";` |
| `nchito` | function | `nchito wonjezera(a, b) { bwezera a + b; }` |
| `bwezera` | return | `bwezera a + b;` |
| `ngati` | if | `ngati x > 3 { lembani "zambiri"; }` |
| `zina` | else | `zina { lembani "zochepa"; }` |
| `zina ngati` | else if | `zina ngati x == 3 { … }` |
| `pamene` | while | `pamene x < 10 { x += 1; }` |
| `choonadi` | true | `ali_bwino = choonadi;` |
| `boza` | false | `ali_bwino = boza;` |

Reserved for the future, and each one is an open issue you can take on: `ndi` (and), `kapena` (or), `ayi` (not), `chokani` (break), `pitirizani` (continue), `kalasi` (class), `tenga … kuchokamu` (import … from), `chita`, `mtundu` and `konza`.

**The rules in short**

- Every statement ends with `;`. Blocks go in `{ }`.
- Numbers: `3`, `2.5`. Text: `"Moni"`. Comments start with `//`.
- Maths: `+ - * / %`, with the usual order (`1 + 2 * 3` is `7`). Comparisons: `== != < > <= >=`.
- `"n = " + 5` joins text and numbers.
- `x += 1`, `-=`, `*=` and `/=` work too.
- Variables made inside a function stay inside it. `ngati` and `pamene` blocks share the variables around them.
- Errors tell you the line, in Nyanja and English: `Vuto pa mzere 3 · Error on line 3: …`

For a full walkthrough with examples you can run, see the [Learn page](https://nylang.iamyami.com/learn). More examples are in [`public/examples/`](public/examples). They're also in the IDE under **Zitsanzo · Examples**.

---

## Run it on your computer

You need [uv](https://docs.astral.sh/uv/) (it installs Python 3.12+ for you). For the web IDE you also need [Node.js](https://nodejs.org/) 18+.

```bash
git clone https://github.com/yamikani37/nyanjaLang.git
cd nyanjaLang
uv sync
```

**Command line:**

```bash
uv run nyanja public/examples/moni.ny
```

Prefer pip? `pip install -e .` installs the same `nyanja` command.

**The web IDE, locally:**

```bash
uv run pywrangler dev
```

Then open <http://localhost:8787>. This runs the real Cloudflare Worker on your machine, so it behaves like the live site.

**Tests:**

```bash
uv run pytest
```

---

## How it's built

```
src/nyanja/lexer.py        text → tokens (KEYWORDS and their English glosses live here)
src/nyanja/parser.py       tokens → syntax tree
src/nyanja/interpreter.py  runs the tree (with safety limits for the web)
src/nyanja/runtime.py      run(code) → output, errors, line, ms
src/nyanja/cli.py          the `nyanja` command
src/api.py                 Flask API: POST /api/run, GET /api/keywords
src/worker.py              Cloudflare Worker entrypoint
public/                    the IDE, the /learn page (plain HTML/CSS/JS, no build step) and examples
tests/                     pytest, including golden tests for every example
```

The website is a [Cloudflare Python Worker](https://developers.cloudflare.com/workers/languages/python/). Cloudflare serves the files in `public/` directly. Only `/api/*` requests run Python.

On the web, a program may run up to 2,000 steps, 100 nested function calls and 64 KB of output. Past that you get a friendly error instead of a hang. The step limit keeps each request inside the Cloudflare free plan's 10 ms CPU limit. It's the `MAX_STEPS` variable in [`wrangler.toml`](wrangler.toml): on a paid plan, raise it (e.g. to `1000000`) and add `[limits] cpu_ms = 30000`. The `nyanja` command on your computer has no step limit.

## Deploying

Deployment runs through GitHub. Every push to `master` runs the tests, then `uv run pywrangler deploy` ([`.github/workflows/deploy.yml`](.github/workflows/deploy.yml)). It needs two repository secrets:

- `CLOUDFLARE_API_TOKEN`: create it in the Cloudflare dashboard → My Profile → API Tokens, using the **Edit Cloudflare Workers** template.
- `CLOUDFLARE_ACCOUNT_ID`: the ID of the account that owns `iamyami.com`.

To deploy by hand instead, run `uv run pywrangler deploy` (it asks you to log in the first time). The custom domain `nylang.iamyami.com` is set in [`wrangler.toml`](wrangler.toml).

## Contribute

NyanjaLang is a learn-together project. Pick an issue labelled `good first issue`, `medium` or `hard`, and read [CONTRIBUTING.md](CONTRIBUTING.md) first.

Made in Zambia by Yamikani Phiri (Yami). See more of my work at **[iamyami.com](https://iamyami.com)**. Licensed under GPL-3.0.
