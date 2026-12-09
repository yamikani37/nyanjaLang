"""Cloudflare Python Worker entrypoint.

Workers Static Assets serves public/ directly; wrangler.toml routes only
/api/* here, to the Flask app in api.py.
"""

from workers import wsgi

from api import app

Default = wsgi.entrypoint(app)
