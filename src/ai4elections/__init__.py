"""Shared helpers for #AI4Elections starter notebooks and Result Trail."""
from .loaders import load_csv, load_jsonl, DATA_DIR
from .checks import integrity_flags

# Result Trail engine (optional deps guarded inside each module)
try:
    from .schemas import EC8AResult, PartyResult, PollingUnit  # noqa: F401
    from .pipeline import run_pipeline, save_json  # noqa: F401
    from .verification import verify  # noqa: F401
except Exception:
    pass
