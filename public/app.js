// NyanjaLang IDE. Plain JavaScript, no build step: edit and refresh.
//
// Map of this file:
//   storage     — localStorage with try/catch (private mode, full disk)
//   keywords    — loaded from /api/keywords, used by the sidebar and highlighter
//   highlight() — turns code into coloured HTML for the <pre> under the <textarea>
//   files       — tabs, autosave, examples, share links
//   run()       — POST /api/run and show the result

(() => {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

  const STORAGE_KEY = "nyanjalang.files.v1";
  const MAX_CODE_BYTES = 20 * 1024;

  // Used until /api/keywords answers (or if it can't be reached).
  const FALLBACK_KEYWORDS = [
    ["lembani", "print", true], ["nchito", "function", true], ["bwezera", "return", true],
    ["ngati", "if", true], ["zina", "else", true], ["pamene", "while", true],
    ["choonadi", "true", true], ["boza", "false", true],
  ].map(([word, en, ready]) => ({ word, en, ready }));

  const DEFAULT_CODE = `// Moni! Programu yanu yoyamba
nchito moni(dzina) {
    lembani "Moni, " + dzina;
}

moni("Yami");
`;

  const els = {
    code: $("#code"),
    highlight: $("[data-highlight]"),
    highlightPre: $(".highlight"),
    gutter: $("[data-gutter]"),
    files: $("[data-files]"),
    output: $("[data-output]"),
    status: $("[data-status]"),
    cursor: $("[data-cursor]"),
    toast: $("[data-toast]"),
    workspace: $(".workspace"),
    exampleSelect: $("#example-select"),
    exampleList: $("[data-example-list]"),
    menu: $("#menu"),
    examples: $("#examples"),
  };

  // ---------------------------------------------------------------- storage

  const storage = {
    load() {
      try {
        const data = JSON.parse(localStorage.getItem(STORAGE_KEY));
        if (data && Array.isArray(data.files) && data.files.length) return data;
      } catch { /* ignore broken or blocked storage */ }
      return null;
    },
    save(data) {
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(data)); } catch { /* ignore */ }
    },
  };

  // --------------------------------------------------------------- keywords

  let keywordSet = new Set(FALLBACK_KEYWORDS.map((k) => k.word));

  function renderKeywords(list) {
    keywordSet = new Set(list.map((k) => k.word));
    for (const ul of $$("[data-keywords]")) {
      const firstSoon = list.findIndex((k) => !k.ready);
      ul.replaceChildren(...list.flatMap((k, i) => {
        const items = [];
        if (i === firstSoon) {
          const divider = document.createElement("li");
          divider.className = "divider";
          divider.textContent = "Posachedwa · Coming soon";
          items.push(divider);
        }
        const li = document.createElement("li");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.dataset.insert = k.word + " ";
        btn.title = k.ready
          ? `Ikani "${k.word}" · Insert "${k.word}"`
          : `Sanakonzedwebe · Not built yet — an open issue you could take on`;
        if (!k.ready) btn.classList.add("soon");
        const ny = document.createElement("span");
        ny.className = "ny";
        ny.textContent = k.word;
        const en = document.createElement("span");
        en.className = "en";
        en.textContent = k.en;
        btn.append(ny, en);
        li.append(btn);
        items.push(li);
        return items;
      }));
    }
    updateEditor();
  }

  async function loadKeywords() {
    renderKeywords(FALLBACK_KEYWORDS);
    try {
      const res = await fetch("/api/keywords");
      if (!res.ok) throw new Error(res.status);
      const data = await res.json();
      // Working keywords first, then the ones waiting for a contributor.
      const list = [...data.keywords].sort((a, b) => Number(b.ready) - Number(a.ready));
      renderKeywords(list);
      if (data.version) {
        const short = data.version.replace(/\.0$/, "");
        $$("[data-version]").forEach((el) => { el.textContent = "v" + short; });
        $$("[data-version-label]").forEach((el) => { el.textContent = "NyanjaLang " + short; });
      }
    } catch { /* keep the fallback list */ }
  }

  // ------------------------------------------------------------ highlighter

  const TOKEN = /(\/\/[^\n]*)|("[^"\n]*"?)|(\d+(?:\.\d+)?)|([A-Za-z_]\w*)/g;

  function escapeHtml(text) {
    return text.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]);
  }

  function highlight(code) {
    let html = "";
    let last = 0;
    let afterNchito = false;
    for (const m of code.matchAll(TOKEN)) {
      html += escapeHtml(code.slice(last, m.index));
      last = m.index + m[0].length;
      const text = escapeHtml(m[0]);
      let cls = "";
      if (m[1]) cls = "c";
      else if (m[2]) cls = "s";
      else if (m[3]) cls = "n";
      else if (keywordSet.has(m[0])) cls = "k";
      else if (afterNchito || /^\s*\(/.test(code.slice(last))) cls = "f";
      if (m[4]) afterNchito = m[0] === "nchito";
      html += cls ? `<span class="tk-${cls}">${text}</span>` : text;
    }
    html += escapeHtml(code.slice(last));
    // A trailing newline needs a character after it or the <pre> is one line short.
    return html + "\n ";
  }

  function updateEditor() {
    const code = els.code.value;
    els.highlight.innerHTML = highlight(code);
    const lines = code.split("\n").length;
    if (els.gutter.dataset.lines !== String(lines)) {
      els.gutter.dataset.lines = lines;
      els.gutter.textContent = Array.from({ length: lines }, (_, i) => i + 1).join("\n");
    }
    syncScroll();
  }

  function syncScroll() {
    els.highlightPre.scrollTop = els.code.scrollTop;
    els.highlightPre.scrollLeft = els.code.scrollLeft;
    els.gutter.scrollTop = els.code.scrollTop;
  }

  function updateCursor() {
    const before = els.code.value.slice(0, els.code.selectionStart);
    const line = before.split("\n").length;
    const col = before.length - before.lastIndexOf("\n");
    els.cursor.textContent = `Mzere ${line}, Ndime ${col}`;
  }

  // ------------------------------------------------------------------ files

  const state = storage.load() || {
    files: [{ name: "moni.ny", code: DEFAULT_CODE }],
    active: 0,
  };
  if (!state.files[state.active]) state.active = 0;

  const activeFile = () => state.files[state.active];

  let saveTimer;
  function scheduleSave() {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => storage.save(state), 300);
  }

  function renderTabs() {
    els.files.replaceChildren(...state.files.map((file, i) => {
      const tab = document.createElement("div");
      tab.className = "file-tab";
      tab.setAttribute("aria-selected", String(i === state.active));
      const name = document.createElement("button");
      name.type = "button";
      name.className = "name";
      name.setAttribute("role", "tab");
      name.setAttribute("aria-selected", String(i === state.active));
      name.textContent = file.name;
      name.addEventListener("click", () => openFile(i));
      tab.append(name);
      if (state.files.length > 1) {
        const close = document.createElement("button");
        close.type = "button";
        close.className = "close";
        close.setAttribute("aria-label", `Tsekani ${file.name} · Close ${file.name}`);
        close.textContent = "✕";
        close.addEventListener("click", () => closeFile(i));
        tab.append(close);
      }
      return tab;
    }));
  }

  function openFile(i) {
    state.active = i;
    els.code.value = activeFile().code;
    els.code.scrollTop = 0;
    els.code.scrollLeft = 0;
    renderTabs();
    updateEditor();
    updateCursor();
    scheduleSave();
  }

  function closeFile(i) {
    const file = state.files[i];
    if (file.code.trim() && !confirm(`Tsekani ${file.name}? Close ${file.name}? Its code will be lost.`)) return;
    state.files.splice(i, 1);
    openFile(Math.min(state.active > i ? state.active - 1 : state.active, state.files.length - 1));
  }

  function uniqueName(base) {
    const names = new Set(state.files.map((f) => f.name));
    if (!names.has(base)) return base;
    const stem = base.replace(/\.ny$/, "");
    for (let n = 2; ; n++) if (!names.has(`${stem}${n}.ny`)) return `${stem}${n}.ny`;
  }

  function addFile(name, code) {
    const existing = state.files.findIndex((f) => f.code === code);
    if (existing !== -1) return openFile(existing);
    state.files.push({ name: uniqueName(name), code });
    openFile(state.files.length - 1);
  }

  // --------------------------------------------------------------- examples

  let examples = [];

  async function loadExamples() {
    try {
      const res = await fetch("/examples/index.json");
      examples = await res.json();
    } catch { return; }
    for (const ex of examples) {
      const opt = document.createElement("option");
      opt.value = ex.file;
      opt.textContent = ex.title;
      els.exampleSelect.append(opt);

      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.innerHTML = `<span></span><span class="file"></span>`;
      btn.firstChild.textContent = ex.title;
      btn.lastChild.textContent = ex.file;
      btn.addEventListener("click", () => { els.examples.close(); openExample(ex.file); });
      li.append(btn);
      els.exampleList.append(li);
    }
  }

  async function openExample(file) {
    try {
      const res = await fetch("/examples/" + encodeURIComponent(file));
      if (!res.ok) throw new Error(res.status);
      addFile(file, await res.text());
      showView("code");
      els.code.focus();
    } catch {
      toast("Sitinathe kutsegula chitsanzo · Couldn't load the example");
    }
  }

  // ------------------------------------------------------------------ share

  function toBase64Url(text) {
    const bytes = new TextEncoder().encode(text);
    let bin = "";
    bytes.forEach((b) => { bin += String.fromCharCode(b); });
    return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }

  function fromBase64Url(text) {
    const b64 = text.replace(/-/g, "+").replace(/_/g, "/");
    const bin = atob(b64 + "===".slice((b64.length + 3) % 4));
    return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
  }

  async function share() {
    const url = `${location.origin}${location.pathname}#code=${toBase64Url(els.code.value)}`;
    if (els.menu.open) els.menu.close();
    try {
      await navigator.clipboard.writeText(url);
      toast("Ulalo wakopedwa · Link copied");
    } catch {
      // Clipboard blocked: put the link in the address bar so it can be copied by hand.
      history.replaceState(null, "", url);
      toast("Kopani ulalo pamwamba · Copy the link from the address bar");
    }
  }

  function loadFromHash() {
    const match = location.hash.match(/^#code=([A-Za-z0-9_-]*)$/);
    if (!match) return;
    try {
      addFile("gawani.ny", fromBase64Url(match[1]));
      toast("Khodi yogawidwa yatsegulidwa · Shared code opened");
    } catch {
      toast("Ulalo uwu suli bwino · This link is broken");
    }
    // Drop the hash so a reload doesn't reopen it; the code is autosaved now.
    history.replaceState(null, "", location.pathname + location.search);
  }

  // -------------------------------------------------------------------- run

  let running = false;

  function setStatus(kind, text) {
    els.status.className = "status " + kind;
    els.status.textContent = text;
  }

  function line(text, cls = "line") {
    const div = document.createElement("div");
    div.className = cls;
    div.textContent = text;
    return div;
  }

  function errorCard(message, lineNo) {
    const card = document.createElement(lineNo ? "button" : "div");
    card.className = "error-card";
    if (lineNo) card.type = "button";
    const title = document.createElement("div");
    title.className = "title";
    title.textContent = lineNo ? `Vuto pa mzere ${lineNo} · Error on line ${lineNo}` : "Vuto · Error";
    const body = document.createElement("div");
    // Show the message without the "Vuto pa mzere N · Error on line N:" prefix.
    body.innerHTML = escapeHtml(message.replace(/^Vuto[^:]*:\s*/, ""))
      .replace(/`([^`]+)`/g, "<code>$1</code>");
    card.append(title, body);
    if (lineNo) {
      const jump = document.createElement("div");
      jump.className = "jump";
      jump.textContent = "Dinani kuti mupite ku mzere · Click to jump to the line";
      card.append(jump);
      card.addEventListener("click", () => goToLine(lineNo));
    }
    return card;
  }

  function goToLine(n) {
    const lines = els.code.value.split("\n");
    const start = lines.slice(0, n - 1).reduce((sum, l) => sum + l.length + 1, 0);
    showView("code");
    els.code.focus();
    els.code.setSelectionRange(start, start + (lines[n - 1] || "").length);
    const top = (n - 3) * parseFloat(getComputedStyle(els.code).lineHeight);
    els.code.scrollTop = Math.max(0, top);
    updateCursor();
  }

  async function run() {
    if (running) return;
    const code = els.code.value;
    if (new TextEncoder().encode(code).length > MAX_CODE_BYTES) {
      setStatus("bad", "Vuto");
      els.output.replaceChildren(errorCard("Khodi yachuluka (Code is larger than 20 KB)"));
      showView("output");
      return;
    }

    running = true;
    $$('[data-action="run"]').forEach((b) => b.setAttribute("aria-busy", "true"));
    setStatus("busy", "Ikuthamanga… · Running…");
    showView("output");
    const started = performance.now();

    const nodes = [line(`$ nyanja ${activeFile().name}`, "prompt")];
    try {
      const res = await fetch("/api/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || res.status);

      const ms = data.ms || Math.round(performance.now() - started);
      for (const text of data.output.replace(/\n$/, "").split("\n")) {
        if (data.output) nodes.push(line(text));
      }
      if (data.errors) {
        nodes.push(errorCard(data.errors, data.line));
        setStatus("bad", "Vuto");
      } else {
        if (!data.output) nodes.push(line("(palibe zotsatira · no output)", "prompt"));
        setStatus("ok", `Zatheka · ${ms} ms`);
      }
    } catch (err) {
      const offline = err instanceof TypeError;
      nodes.push(errorCard(offline
        ? "Sitinathe kufikira seva (Couldn't reach the server — check your connection)"
        : String(err.message || err)));
      setStatus("bad", "Vuto");
    } finally {
      els.output.replaceChildren(...nodes);
      running = false;
      $$('[data-action="run"]').forEach((b) => b.removeAttribute("aria-busy"));
    }
  }

  function clearOutput() {
    els.output.replaceChildren();
    setStatus("", "");
  }

  // ------------------------------------------------------- editor behaviour

  function insertText(text) {
    const ta = els.code;
    ta.focus();
    // execCommand keeps the browser's undo history; fall back if it's gone.
    if (!document.execCommand("insertText", false, text)) {
      ta.setRangeText(text, ta.selectionStart, ta.selectionEnd, "end");
      ta.dispatchEvent(new Event("input"));
    }
  }

  let tabEscapes = false;

  function onKeyDown(e) {
    const ta = els.code;
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      run();
      return;
    }
    if (e.key === "Escape") { tabEscapes = true; return; }
    if (e.key === "Tab" && !tabEscapes && !e.ctrlKey && !e.altKey) {
      e.preventDefault();
      if (e.shiftKey) {
        const start = ta.value.lastIndexOf("\n", ta.selectionStart - 1) + 1;
        const spaces = ta.value.slice(start, start + 4).match(/^ */)[0].length;
        if (spaces) {
          const pos = ta.selectionStart;
          ta.setSelectionRange(start, start + spaces);
          insertText("");
          ta.setSelectionRange(Math.max(start, pos - spaces), Math.max(start, pos - spaces));
        }
      } else {
        insertText("    ");
      }
      return;
    }
    tabEscapes = false;
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
      // Keep the indent of the current line; indent one more after "{".
      const before = ta.value.slice(0, ta.selectionStart);
      const current = before.slice(before.lastIndexOf("\n") + 1);
      let indent = current.match(/^ */)[0];
      if (/\{\s*$/.test(current)) indent += "    ";
      e.preventDefault();
      insertText("\n" + indent);
    }
    if (e.key === "}") {
      // Typing "}" on a line of only spaces removes one level of indent.
      const before = ta.value.slice(0, ta.selectionStart);
      const current = before.slice(before.lastIndexOf("\n") + 1);
      if (/^ {4,}$/.test(current) && ta.selectionStart === ta.selectionEnd) {
        e.preventDefault();
        ta.setSelectionRange(ta.selectionStart - 4, ta.selectionStart);
        insertText("}");
      }
    }
  }

  // ------------------------------------------------------------ phone views

  function showView(view) {
    els.workspace.dataset.view = view;
    $("#tab-code").setAttribute("aria-selected", String(view === "code"));
    $("#tab-output").setAttribute("aria-selected", String(view === "output"));
  }

  let toastTimer;
  function toast(text) {
    els.toast.textContent = text;
    els.toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => els.toast.classList.remove("show"), 2600);
  }

  // ----------------------------------------------------------------- wiring

  els.code.addEventListener("input", () => {
    activeFile().code = els.code.value;
    updateEditor();
    updateCursor();
    scheduleSave();
  });
  els.code.addEventListener("scroll", syncScroll);
  els.code.addEventListener("keydown", onKeyDown);
  ["keyup", "click", "select", "focus"].forEach((ev) => els.code.addEventListener(ev, updateCursor));

  document.addEventListener("click", (e) => {
    const target = e.target.closest("[data-action], [data-insert], [data-close]");
    if (!target) return;
    if (target.dataset.insert !== undefined) {
      if (target.closest("dialog")) target.closest("dialog").close();
      showView("code");
      insertText(target.dataset.insert);
      return;
    }
    if (target.hasAttribute("data-close")) { target.closest("dialog").close(); return; }
    ({
      run,
      share,
      clear: clearOutput,
      examples: () => els.examples.showModal(),
      "new-file": () => addFile("fayilo.ny", ""),
    })[target.dataset.action]?.();
  });

  // Helper keys must not steal focus, or the phone keyboard closes.
  $$(".helper-keys button").forEach((b) => b.addEventListener("pointerdown", (e) => e.preventDefault()));

  // Click on the dark backdrop closes a sheet.
  [els.menu, els.examples].forEach((dialog) => {
    dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
  });

  $("#menu-open").addEventListener("click", () => els.menu.showModal());
  $("#tab-code").addEventListener("click", () => showView("code"));
  $("#tab-output").addEventListener("click", () => showView("output"));

  els.exampleSelect.addEventListener("change", () => {
    if (els.exampleSelect.value) openExample(els.exampleSelect.value);
    els.exampleSelect.value = "";
  });

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter" && e.target !== els.code) {
      e.preventDefault();
      run();
    }
  });

  window.addEventListener("hashchange", loadFromHash);
  window.addEventListener("beforeunload", () => storage.save(state));

  if (/Mac|iPhone|iPad/.test(navigator.platform)) {
    $$("[data-run-hint]").forEach((el) => { el.textContent = "⌘ ↵"; });
  }

  renderTabs();
  openFile(state.active);
  loadFromHash();
  loadKeywords();
  loadExamples();
})();
