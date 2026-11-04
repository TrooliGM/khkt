"""Loopback-only UI harness. Not imported by the deployed app.

Existing synthetic Member/Firebase fixture and a fresh local SQLite file;
no Neon, credentials, migrations, quota resets, or real model calls.
"""
from browser_fixture import app
