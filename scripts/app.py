"""Task 8 - web interface. Run with: python -m scripts.app, then open http://127.0.0.1:5000

On a server: gunicorn scripts.app:app (see render.yaml).
"""
from flask import Flask, render_template_string, request

from ubasearch.engine import SearchEngine
from ubasearch.snippets import snippet_parts

app = Flask(__name__)
engine = SearchEngine()          # indexes are loaded once, at start-up

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ (query ~ ' - ') if query }}UBaSearch</title>
<style>
  :root { color-scheme: light dark; --muted: #6b7280; --accent: #1d4ed8; }
  body { font: 16px/1.5 system-ui, sans-serif; max-width: 52rem; margin: 2rem auto; padding: 0 1rem; }
  h1 { margin: 0 0 .25rem; font-size: 1.6rem; } h1 span { color: var(--accent); }
  .sub, .meta, .score { color: var(--muted); font-size: .9rem; }
  form { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; margin: 1rem 0; }
  input[type=text] { flex: 1 1 24rem; font-size: 1rem; padding: .55rem .7rem; border: 1px solid #9ca3af; border-radius: .4rem; }
  button { font-size: 1rem; padding: .55rem 1.1rem; border: 0; border-radius: .4rem; background: var(--accent); color: white; cursor: pointer; }
  fieldset { border: 0; padding: 0; margin: 0; display: flex; gap: .9rem; font-size: .9rem; }
  .msg { padding: .6rem .8rem; border-left: 4px solid #d97706; background: rgba(217,119,6,.1); margin: 1rem 0; }
  .hit { margin: 1.3rem 0; } .hit h2 { font-size: 1.05rem; margin: 0; }
  .hit p { margin: .2rem 0 0; } mark { background: #fde68a; color: inherit; padding: 0 .1em; }
  @media (prefers-color-scheme: dark) { mark { background: #854d0e; } }
  .help code { font-size: .85rem; }
</style></head><body>
<h1>UBa<span>Search</span></h1>
<div class="sub">Mini search engine over the Cranfield collection ({{ n_docs }} documents) · ranking with {{ model }}</div>
<form method="get">
  <input type="text" name="q" value="{{ query }}" placeholder='e.g. heat transfer in boundary layers' autofocus aria-label="Query">
  <button>Search</button>
  <fieldset><legend class="sub" style="display:none">Mode</legend>
    {% for value, label in modes %}
      <label><input type="radio" name="mode" value="{{ value }}" {{ 'checked' if value == mode }}> {{ label }}</label>
    {% endfor %}
  </fieldset>
</form>
{% if result %}
  {% if result.message %}<div class="msg">{{ result.message }}</div>{% endif %}
  {% if result.unknown_terms %}<div class="meta">Not in the collection: {{ result.unknown_terms | join(', ') }}</div>{% endif %}
  {% if result.hits %}
    <div class="meta">Top {{ result.hits | length }} of {{ result.total }} matching documents · {{ result.model }} · {{ '%.0f' % (result.seconds * 1000) }} ms</div>
    {% for hit in result.hits %}
      <div class="hit">
        <h2>{{ hit.rank }}. {{ hit.title }} <span class="score">[doc {{ hit.doc_id }}{{ (' · %.3f' % hit.score) if hit.score is not none }}]</span></h2>
        <p>{% set words, before, after = hit.parts %}{{ '… ' if before }}{% for w, m in words %}{% if m %}<mark>{{ w }}</mark>{% else %}{{ w }}{% endif %} {% endfor %}{{ '…' if after }}{% if not words %}<span class="meta">(no abstract)</span>{% endif %}</p>
      </div>
    {% endfor %}
  {% endif %}
{% else %}
  <div class="help sub">Ranked: <code>heat transfer in boundary layers</code> ·
  Boolean: <code>wing AND lift AND NOT supersonic</code> · Phrase: <code>"boundary layer" AND NOT laminar</code></div>
{% endif %}
</body></html>"""


@app.route("/")
def home():
    query = request.args.get("q", "")
    modes = [("auto", "Auto"), ("ranked", "Ranked"), ("boolean", "Boolean")]
    if engine.feedback_available:
        modes.append(("feedback", "Ranked + feedback"))
    mode = request.args.get("mode", "auto")
    if mode not in dict(modes):
        mode = "auto"
    result = None
    if "q" in request.args:
        result = engine.search(query, "ranked" if mode == "feedback" else mode,
                               feedback=(mode == "feedback"))
        words = query.replace('"', " ").split()
        for hit in result.hits:
            hit.parts = snippet_parts(hit.text, words)
    return render_template_string(PAGE, query=query, mode=mode, modes=modes, result=result,
                                  model=engine.model, n_docs=len(engine.ranking_index.doc_len))


if __name__ == "__main__":
    import os
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
