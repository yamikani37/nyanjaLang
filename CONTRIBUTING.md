# Contributing to NyanjaLang

Takulandirani! Welcome.

NyanjaLang is a **learn-together project**. The language is a means to an end: the point is that you come out the other side understanding how a programming language works. A PR that taught you something is worth more than a big PR you don't understand.

## How it works

1. **Pick an issue.** Look for one labelled [`good first issue`](https://github.com/yamikani37/nyanjaLang/labels/good%20first%20issue), `medium` or `hard`. Comment that you're taking it, so two people don't do the same work.
2. **Read the code it touches.** Start with [README → How it's built](README.md#how-its-built). Every part of the language is a few hundred lines at most.
3. **Write your learning note** (see below) as you go, not at the end.
4. **Make the change, with tests.** Add or update tests in `tests/`. If you add a language feature, add an example to `public/examples/` with its expected output in `tests/golden/`.
5. **Open a PR** that links the issue and your learning note. CI runs `pytest` on every PR, so it must pass.

## Learning notes

Every PR adds a short note at `learn/<issue-number>-<topic>.md`, for example `learn/12-kapena-ndi.md`. It doesn't need to be polished. Include:

- what you set out to do
- what you read or tried, including what didn't work
- one thing you understand now that you didn't before
- anything you're still unsure about

Half a page is plenty. These notes become a guide for the next person who takes on a similar issue.

## About AI tools

**Heavy AI use is discouraged unless you share real notes.** You may use AI to explain an error or a concept, the way you'd ask a friend. If you use it to write most of your change, you've skipped the part of the project that matters. If you did lean on AI, say so in your learning note and explain in your own words what the code does and why. A PR whose author can't explain it won't be merged.

## Setting up

```bash
git clone https://github.com/yamikani37/nyanjaLang.git
cd nyanjaLang
uv sync                 # installs Python deps (needs https://docs.astral.sh/uv/)
uv run pytest           # all tests should pass before you start
uv run nyanja public/examples/moni.ny
uv run pywrangler dev   # the IDE at http://localhost:8787 (needs Node.js)
```

Work on a branch named after the issue, like `12-kapena-ndi`.

## Where things go

| I want to… | Edit |
|---|---|
| add a keyword | `KEYWORDS`, `GLOSSES` and (once it works) `IMPLEMENTED` in `src/nyanja/lexer.py`, then the parser and interpreter. The IDE sidebar and syntax colours update automatically from `/api/keywords`. |
| change syntax | `src/nyanja/parser.py` (the grammar is in its docstring) |
| change what code does | `src/nyanja/interpreter.py` |
| improve an error message | wherever `NyanjaError(ny, en, line)` is raised. Always give both Nyanja and English. |
| change the IDE | `public/index.html`, `public/style.css`, `public/app.js`. There's no build step: save and refresh. |
| add an example | `public/examples/<name>.ny`, `public/examples/index.json`, `tests/golden/<name>.out` |

## Style

- Keep it readable for beginners: clear names, short functions, a comment where something is surprising.
- Error messages are bilingual: `NyanjaError("Nyanja message", "English message", line)`.
- Don't add dependencies without discussing it in the issue first.
- The IDE stays plain HTML/CSS/JS with no framework or bundler, so anyone can contribute.

Zikomo! Thank you for helping build the language.
