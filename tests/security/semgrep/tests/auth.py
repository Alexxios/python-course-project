"""Semgrep fixtures only: deliberately unsafe examples, never imported or executed."""

import ast
import json
import os
import pickle
import random
import secrets
import ssl
import subprocess

import httpx
import jwt
import yaml
from fastapi import FastAPI
from sqlalchemy import text


def examples(value, database, app):
    # ruleid: no-disabled-tls-verification
    httpx.get("https://example.test", verify=False)
    # ruleid: no-disabled-tls-verification
    ssl._create_unverified_context()
    # ok: no-disabled-tls-verification
    httpx.get("https://example.test", verify=True)
    # ok: no-disabled-tls-verification
    ssl.create_default_context()
    # ruleid: no-debug-server
    FastAPI(debug=True)
    # ruleid: no-debug-server
    app.run(debug=True)
    # ok: no-debug-server
    FastAPI(debug=False)
    # ok: no-debug-server
    app.run(debug=False)
    # ruleid: no-shell-command-interpolation
    subprocess.run(value, shell=True)
    # ruleid: no-shell-command-interpolation
    os.system(value)
    # ok: no-shell-command-interpolation
    subprocess.run(["echo", value], shell=False, check=True)
    # ruleid: no-interpolated-sql
    text(f"SELECT * FROM users WHERE name = '{value}'")
    # ruleid: no-interpolated-sql
    text("SELECT * FROM users WHERE name = '%s'" % value)  # noqa: UP031 - rule fixture
    # ruleid: no-interpolated-sql
    text("SELECT * FROM users WHERE name = '{}'".format(value))  # noqa: UP032 - rule fixture
    # ruleid: no-interpolated-sql
    database.exec_driver_sql(f"SELECT * FROM users WHERE name = '{value}'")
    # ok: no-interpolated-sql
    database.execute(text("SELECT * FROM users WHERE name = :name"), {"name": value})
    # ruleid: no-executable-input
    eval(value)
    # ruleid: no-executable-input
    exec(value)
    # ok: no-executable-input
    ast.literal_eval(value)
    # ruleid: no-unverified-jwt
    jwt.decode(value, options={"verify_signature": False})
    # ruleid: no-unverified-jwt
    jwt.decode(value, verify=False)
    # ok: no-unverified-jwt
    jwt.decode(value, "public-key", algorithms=["RS256"], options={"verify_signature": True})
    # ruleid: no-unsafe-deserialization
    pickle.loads(value)
    # ruleid: no-unsafe-deserialization
    pickle.load(value)
    # ruleid: no-unsafe-deserialization
    yaml.unsafe_load(value)
    # ok: no-unsafe-deserialization
    yaml.safe_load(value)
    # ok: no-unsafe-deserialization
    json.loads(value)
    # ok: no-insecure-token-randomness
    secrets.token_urlsafe(32)
    # ruleid: no-insecure-token-randomness
    random.choice(["a", "b"])
    # ruleid: no-insecure-token-randomness
    random.getrandbits(128)
