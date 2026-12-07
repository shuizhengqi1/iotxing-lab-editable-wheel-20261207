# Agent notes

Install and test the same way as local development:

    python -m venv .venv
    .venv/bin/pip install -e ".[test]"
    .venv/bin/pytest -q

Do not skip tests. Receipt wording lives in templates; keep the legal footer intact.
