// Shared NyanjaLang syntax highlighter, used by the IDE (app.js) and the
// Learn page (learn.js). It returns HTML with <span class="tk-…"> tokens:
//   tk-k keyword · tk-s string · tk-n number · tk-c comment · tk-f function name
(() => {
  "use strict";

  const TOKEN = /(\/\/[^\n]*)|("[^"\n]*"?)|(\d+(?:\.\d+)?)|([A-Za-z_]\w*)/g;

  function escapeHtml(text) {
    return text.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  }

  function highlight(code, keywords) {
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
      else if (keywords.has(m[0])) cls = "k";
      else if (afterNchito || /^\s*\(/.test(code.slice(last))) cls = "f";
      if (m[4]) afterNchito = m[0] === "nchito";
      html += cls ? `<span class="tk-${cls}">${text}</span>` : text;
    }
    return html + escapeHtml(code.slice(last));
  }

  // Share links: #code=<base64url of the UTF-8 source>.
  function toBase64Url(text) {
    let bin = "";
    new TextEncoder().encode(text).forEach((b) => { bin += String.fromCharCode(b); });
    return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  }

  function fromBase64Url(text) {
    const b64 = text.replace(/-/g, "+").replace(/_/g, "/");
    const bin = atob(b64 + "===".slice((b64.length + 3) % 4));
    return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
  }

  window.Nyanja = { highlight, escapeHtml, toBase64Url, fromBase64Url };
})();
