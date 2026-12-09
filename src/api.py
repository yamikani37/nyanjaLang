"""The HTTP API behind the IDE. Static files (public/) never reach this app;
Cloudflare serves them directly. Only /api/* requests come here.

Kept separate from worker.py so tests can import it without the Workers
runtime.
"""

from flask import Flask, jsonify, request

from nyanja import __version__
from nyanja.lexer import keyword_table
from nyanja.runtime import run

MAX_CODE_BYTES = 20 * 1024

# How many steps a program may take on the website. Each step costs about
# 2 µs of CPU in the Worker; the Cloudflare free plan allows 10 ms per
# request, so 2,000 steps leaves headroom. Override it with the MAX_STEPS
# variable in wrangler.toml (e.g. raise it to 1000000 on a paid plan).
DEFAULT_WEB_MAX_STEPS = 2_000


def max_steps():
    """MAX_STEPS from the Worker's environment, or the free-plan default."""
    env = request.environ.get("workers.env")
    value = getattr(env, "MAX_STEPS", None) if env is not None else None
    try:
        return int(value) if value else DEFAULT_WEB_MAX_STEPS
    except (TypeError, ValueError):
        return DEFAULT_WEB_MAX_STEPS


def bad_request(ny, en):
    return jsonify({"error": f"{ny} ({en})"}), 400


def create_app():
    app = Flask(__name__)

    @app.post("/api/run")
    def run_code():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or not isinstance(payload.get("code"), str):
            return bad_request("Palibe khodi", 'Send JSON like {"code": "lembani 1;"}')
        code = payload["code"]
        if len(code.encode("utf-8")) > MAX_CODE_BYTES:
            return bad_request("Khodi yachuluka", f"Code is larger than {MAX_CODE_BYTES // 1024} KB")

        result = run(code, max_steps=max_steps())
        return jsonify({
            "output": result.output,
            "errors": result.errors,
            "line": result.line,
            "ms": result.ms,
        })

    @app.get("/api/keywords")
    def keywords():
        return jsonify({"version": __version__, "keywords": keyword_table(), "max_steps": max_steps()})

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "Sitinapeze (Not found)"}), 404

    @app.errorhandler(405)
    def wrong_method(_):
        return jsonify({"error": "Njira yolakwika (Method not allowed)"}), 405

    return app


app = create_app()
