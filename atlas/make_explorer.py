#!/usr/bin/env python3
"""Generate atlas/index.html, a static filterable explorer, from data/atlas.json."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "data" / "atlas.json").read_text(encoding="utf-8"))

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Time Travel Mechanics Atlas</title>
<style>
  body { font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 880px; padding: 0 1rem; line-height: 1.5; }
  h1 { margin-bottom: .25rem; }
  .sub { color: #555; margin-top: 0; }
  .filters { display: flex; flex-wrap: wrap; gap: .5rem; margin: 1rem 0; }
  select, input { padding: .4rem; font-size: 1rem; }
  .card { border: 1px solid #ddd; border-radius: 8px; padding: 1rem; margin: .75rem 0; }
  .card h2 { margin: 0 0 .25rem; font-size: 1.15rem; }
  .tags { color: #444; font-size: .9rem; }
  .badge { background: #eef; border-radius: 4px; padding: .05rem .4rem; margin-right: .3rem; }
  .maintainer { background: #ffe9c9; }
  footer { color: #555; font-size: .9rem; margin-top: 2rem; }
</style>
</head>
<body>
<h1>Time Travel Mechanics Atlas</h1>
<p class="sub">Games classified by what time does in play. Data: CC0. <span id="count"></span></p>
<div class="filters">
  <input id="q" type="search" placeholder="Search title or tag">
  <select id="model"><option value="">Any timeline model</option></select>
  <select id="remembers"><option value="">Who remembers: any</option></select>
  <label><input type="checkbox" id="free"> Verified free</label>
  <label><input type="checkbox" id="browser"> Plays in browser</label>
</div>
<div id="list"></div>
<footer>Classifications are editorial and carry a confidence level in the data.
Disagree with one? Open an issue with a source. Maintainer's own work is declared.</footer>
<script>
const ENTRIES = __DATA__;
const $ = id => document.getElementById(id);
const esc = t => String(t).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
for (const key of ["timeline_model", "who_remembers"]) {
  const sel = key === "timeline_model" ? $("model") : $("remembers");
  [...new Set(ENTRIES.map(e => e[key]))].sort().forEach(v => {
    const o = document.createElement("option"); o.value = v; o.textContent = v; sel.appendChild(o);
  });
}
function render() {
  const q = $("q").value.toLowerCase();
  const rows = ENTRIES.filter(e =>
    (!$("model").value || e.timeline_model === $("model").value) &&
    (!$("remembers").value || e.who_remembers === $("remembers").value) &&
    (!$("free").checked || e.free === true) &&
    (!$("browser").checked || e.browser === true) &&
    (!q || (e.title + " " + e.mechanic_tags.join(" ")).toLowerCase().includes(q)));
  $("count").textContent = rows.length + " of " + ENTRIES.length + " entries.";
  $("list").innerHTML = rows.map(e => `
    <article class="card">
      <h2><a href="${esc(e.url)}">${esc(e.title)}</a></h2>
      <p>${esc(e.description)}</p>
      <p class="tags">
        <span class="badge">${e.timeline_model}</span>
        <span class="badge">remembers: ${e.who_remembers}</span>
        ${e.loop_span ? `<span class="badge">${e.loop_span}</span>` : ""}
        ${e.free === true ? '<span class="badge">free</span>' : ""}
        ${e.browser === true ? '<span class="badge">browser</span>' : ""}
        ${e.maintainer_work ? '<span class="badge maintainer">maintainer work</span>' : ""}
      </p>
      <p class="tags">${esc(e.mechanic_tags.join(" · "))} · confidence: ${esc(e.classification_confidence)}</p>${e.notes ? `<p class="tags">${esc(e.notes)}</p>` : ""}
    </article>`).join("") || "<p>No entries match.</p>";
}
["q", "model", "remembers", "free", "browser"].forEach(id =>
  $(id).addEventListener("input", render));
render();
</script>
</body>
</html>
"""

out = html.replace("__DATA__", json.dumps(data["entries"], ensure_ascii=False))
(HERE / "index.html").write_text(out, encoding="utf-8")
print("wrote index.html", len(out), "bytes")
