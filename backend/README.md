# SDC backend

Python 3.12, managed with [uv](https://docs.astral.sh/uv/).

```bash
uv sync                          # create .venv and install deps
uv run sdc-api                   # FastAPI on :8000 (docs at /docs)
uv run pytest                    # tests
uv run ruff check . && uv run ruff format --check .
uv run python evals/run_evals.py # offline evals
uv run sdc-hello-bedrock         # first Converse call (needs AWS creds)
```

See the root README for the module map.
