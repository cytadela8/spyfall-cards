import importlib.util
from pathlib import Path


def _load_module():
    path = Path("scripts/generate_spy_style_batch.py")
    spec = importlib.util.spec_from_file_location("generate_spy_style_batch", path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_resume_ignores_stale_insufficient_balance_output() -> None:
    module = _load_module()
    stale_output = (
        "inference.sh v1.7.10\n\n"
        "Failed to submit task: insufficient balance. "
        "add credits at: https://app.inference.sh/settings/billing\n"
    )
    assert module.load_resumable_url(stale_output, "Szkoła") is None
