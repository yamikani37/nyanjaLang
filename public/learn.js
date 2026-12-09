// Learn page: highlight examples, add "Try it" links that open each example
// in the editor, and fill the keyword table from /api/keywords.
(() => {
  "use strict";

  const { highlight, escapeHtml, toBase64Url } = window.Nyanja;
  const FALLBACK = ["lembani", "nchito", "bwezera", "ngati", "zina", "pamene", "choonadi", "boza"];
  let keywords = new Set(FALLBACK);

  const examples = [...document.querySelectorAll("pre[data-example]")];
  const sources = examples.map((pre) => pre.textContent);

  function paint() {
    examples.forEach((pre, i) => { pre.innerHTML = highlight(sources[i], keywords); });
  }

  examples.forEach((pre, i) => {
    const link = document.createElement("a");
    link.className = "try";
    link.href = "/#code=" + toBase64Url(sources[i]);
    link.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4l13 8-13 8z"/></svg> Yesani · Try it`;
    pre.closest("figure").append(link);
  });
  paint();

  fetch("/api/keywords")
    .then((res) => (res.ok ? res.json() : Promise.reject(res.status)))
    .then((data) => {
      keywords = new Set(data.keywords.map((k) => k.word));
      paint();

      const rows = [...data.keywords]
        .sort((a, b) => Number(b.ready) - Number(a.ready))
        .map((k) => `<tr class="${k.ready ? "" : "soon"}"><td><code>${escapeHtml(k.word)}</code></td>` +
          `<td>${escapeHtml(k.en)}</td>` +
          `<td>${k.ready ? "Ikugwira · works" : "Posachedwa · coming soon"}</td></tr>`);
      document.querySelector("[data-keyword-rows]").innerHTML = rows.join("");

      if (data.max_steps) {
        document.querySelectorAll("[data-max-steps]").forEach((el) => {
          el.textContent = data.max_steps.toLocaleString("en");
        });
      }
      if (data.version) {
        const short = data.version.replace(/\.0$/, "");
        document.querySelectorAll("[data-version]").forEach((el) => { el.textContent = "v" + short; });
        document.querySelectorAll("[data-version-label]").forEach((el) => { el.textContent = "NyanjaLang " + short; });
      }
    })
    .catch(() => { /* the static table and numbers stay */ });
})();
