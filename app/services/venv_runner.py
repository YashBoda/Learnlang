import json
import subprocess
from pathlib import Path
from typing import Any

from app.config import settings


WORKER_PATH = Path(__file__).resolve().parents[1] / "workers" / "inference_worker.py"
INFERENCE_TIMEOUT_SECONDS = 3600


def run_inference(
    interpreter: Path,
    operation: str,
    payload: dict[str, Any],
) -> Any:
    if not interpreter.is_file():
        raise FileNotFoundError(
            f"The configured interpreter for {operation} does not exist: {interpreter}"
        )

    if not WORKER_PATH.is_file():
        raise FileNotFoundError(f"Inference worker not found: {WORKER_PATH}")

    result = subprocess.run(
        [str(interpreter), str(WORKER_PATH), operation],
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True,
        text=True,
        cwd=settings.project_root,
        timeout=INFERENCE_TIMEOUT_SECONDS,
        check=False,
    )

    if result.returncode:
        error = result.stderr.strip() or "No error details were reported."
        raise RuntimeError(
            f"Inference stage '{operation}' failed with exit code "
            f"{result.returncode}: {error[-4000:]}"
        )

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        output = result.stdout.strip()[-1000:] or "<empty output>"
        raise RuntimeError(
            f"Inference stage '{operation}' returned invalid JSON: {output}"
        ) from exc
