# Draft issues

Paste each one into GitHub as a new issue with the label shown. Each one names the files to read first and what "done" means. Every PR also needs a learning note in `learn/<issue-number>-<topic>.md` (see CONTRIBUTING.md).

---

## 1. `ndi`, `kapena`, `ayi` (and, or, not)

**Label:** `good first issue`

The keywords `ndi` (and), `kapena` (or) and `ayi` (not) are reserved in `src/nyanja/lexer.py`, but the parser rejects them today.

```nyanja
ngati x > 0 ndi x < 10 { lembani "pakati"; }
ngati ayi ali_bwino { lembani "ayi"; }
```

**What to do**
- In `src/nyanja/parser.py`, add two precedence levels below comparison: `kapena` lowest, then `ndi`. Make `ayi` a unary operator next to `-`. The grammar is in the docstring at the top of the file, so update that too.
- In `src/nyanja/interpreter.py`, `ndi` and `kapena` should short-circuit: `boza ndi f()` must not call `f`.
- Add `ndi`, `kapena` and `ayi` to `IMPLEMENTED` in `lexer.py`. The IDE then shows them as ready.

**Done when** there are parser and interpreter tests, one for short-circuiting, and the README keyword table lists the three keywords.

---

## 2. `chokani` and `pitirizani` (break and continue)

**Label:** `good first issue`

Inside a `pamene` loop, `chokani;` should leave the loop and `pitirizani;` should skip to the next round.

```nyanja
n = 0;
pamene choonadi {
    n += 1;
    ngati n % 2 == 0 { pitirizani; }
    ngati n > 7 { chokani; }
    lembani n;
}
```

**What to do**
- Add `Break` and `Continue` nodes in `parser.py`.
- In `interpreter.py`, use small exception classes, like the existing `ReturnSignal`, and catch them in `eval_While`.
- Using `chokani` outside a loop should give a clear bilingual `NyanjaError`.

**Done when** there are tests for both keywords, for nested loops (`chokani` only leaves the inner loop) and for the outside-a-loop error.

---

## 3. Better Nyanja in error messages

**Label:** `good first issue`

Every error has a Nyanja half and an English half: `NyanjaError("…", "…", line)`. Some of the Nyanja was written quickly and may be stiff, unclear or wrong.

**What to do**
- Search for `NyanjaError(` across `src/nyanja/` and read each Nyanja message as a learner would.
- Improve any that sound unnatural, and make the wording consistent, for example always `mzere` for line and `nchito` for function.
- Check the Nyanja text in the IDE as well (`public/index.html`, `public/app.js`).

**Done when** the PR lists each message before and after, and a second Nyanja speaker has reviewed it.

---

## 4. Lists and indexing

**Label:** `medium`

```nyanja
zipatso = ["mango", "nthochi", "papaya"];
lembani zipatso[0];
zipatso[1] = "malalanje";
lembani kutalika(zipatso);
```

**What to do**
- Lexer: add `[`, `]`.
- Parser: list literals in `parse_primary`, indexing after a primary (`x[0]`), and assignment to an index.
- Interpreter: Python lists underneath. An out-of-range index must give a friendly `NyanjaError`, not a Python `IndexError`.
- A built-in `kutalika(x)` (length) needs a small mechanism for built-in functions. Design it so more can be added later.
- Printing a list should look like NyanjaLang, e.g. `["mango", "nthochi"]`. Booleans inside should print as `choonadi`/`boza`.
- The output cap and step counter must still protect against huge lists.

**Done when** there are tests, a `public/examples/mndandanda.ny` example with its golden file, and README docs.

---

## 5. An interactive REPL

**Label:** `medium`

Running `nyanja` with no file should start an interactive prompt that keeps variables between lines:

```
$ nyanja
NyanjaLang 0.2 · lembani `tulukani` kuti mutuluke
>>> x = 5;
>>> lembani x * 2;
10
```

**What to do**
- In `src/nyanja/cli.py`, keep one `Interpreter` alive across inputs.
- Handle multi-line input: keep reading while `{` and `}` aren't balanced.
- Errors print and the REPL carries on. Ctrl+D or `tulukani` exits.

**Done when** there are tests that drive the REPL through stdin, and the README documents it.

---

## 6. Classes with `kalasi`

**Label:** `hard`

Design and build simple classes. Start by writing the design in the issue: syntax, how `konza` (make) creates an object, how methods see their object, and what printing an object shows. Get agreement on the design before you write code.

```nyanja
kalasi Galu {
    nchito konza(dzina) { iye.dzina = dzina; }
    nchito uwa() { lembani iye.dzina + " akuti: wuu!"; }
}
g = Galu("Bingo");
g.uwa();
```

**Done when** the design doc is in `docs/`, with tests, an example and a README section.

---

## 7. Modules with `tenga … kuchokamu`

**Label:** `hard`

Let one `.ny` file use functions from another:

```nyanja
tenga moni kuchokamu "zothandiza.ny";
```

**What to think about**
- Paths are resolved relative to the importing file in the CLI. In the web IDE, imports could come from the other open tabs. Decide how, and write it down.
- Circular imports.
- Safety on the server: no access to the server's filesystem, ever.

**Done when** the CLI and the IDE both work, with tests for missing files and circular imports.

---

## 8. VS Code extension

**Label:** `hard`

A VS Code extension for `.ny` files:

- a TextMate grammar for syntax highlighting, using the same colours and keyword list as the IDE. Ideally generate the keyword list from `/api/keywords` or `lexer.py` so it never drifts.
- a "Run file" command that calls the `nyanja` CLI
- the bracket and comment configuration

Put it in `editors/vscode/` with its own README. Publishing to the Marketplace can be a follow-up.

**Done when** someone else can install it from a `.vsix` and highlight and run `public/examples/*.ny`.
