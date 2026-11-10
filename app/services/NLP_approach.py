"""
LearnLang pipeline orchestrator.

Each stage script runs with the Python interpreter from its own virtual environment.
Each stage script must read one JSON object from stdin and print one JSON object to stdout.

Stage contracts:
  detect:   {"audio_path": "..."} -> {"language": "Kannada", ...}
  transcribe: {"audio_path": "...", "language": "Kannada"} ->
             {"text": "...", "start": 0.0, "end": 54.0}
             (or {"ctc": "...", "rnnt": "...", "start": 0.0, "end": 54.0})
  translate: {"text": "...", "input_language": "Kannada",
              "output_language": "English"} -> {"text": "..."}
  romanize: {"text": "...", "language": "Kannada"} -> {"text": "..."}
  align:    {"local": "...", "english": "...", "language": "Kannada"} ->
            {"alignments": [{"source": "...", "target": "...", "score": 0.8}, ...]}

Use config.json to set real venv Python and stage script paths.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = ROOT / "config.json"

audio_folder_name = "DdTmRLPTd1r"
# Hardcoded input audio path
AUDIO_PATH = Path(r"C:\Users\yash\Desktop\LearnLang\Extracted Audios") / audio_folder_name / "audio.wav"

# Hardcoded output JSON path
OUTPUT_PATH = Path(r"C:\Users\yash\Desktop\LearnLang\Backend\NLP_Approach_Output") / f"{audio_folder_name}.json"


def load_config():
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Missing {CONFIG_PATH}. Create config.json from the example."
        )
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def resolve_path(value):
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def run_stage(stage_name, payload, config, timeout=None):
    """Run one stage in its configured venv and exchange JSON over stdin/stdout."""
    stage = config["stages"].get(stage_name)
    if not stage:
        raise KeyError(f"No configuration found for stage '{stage_name}'")

    python_exe = resolve_path(stage["python"])
    script = resolve_path(stage["script"])

    if not python_exe.exists():
        raise FileNotFoundError(
            f"Python executable for stage '{stage_name}' not found: {python_exe}"
        )
    if not script.exists():
        raise FileNotFoundError(
            f"Script for stage '{stage_name}' not found: {script}"
        )

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    command = [str(python_exe), str(script), "--json-stdin"]

    result = subprocess.run(
        command,
        input=json.dumps(payload, ensure_ascii=False),
        text=True,
        encoding="utf-8",
        capture_output=True,
        cwd=str(ROOT),
        env=env,
        timeout=timeout or stage.get("timeout", 3600),
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Stage '{stage_name}' failed (exit {result.returncode}).\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )

    # Stage scripts should print only the JSON result to stdout.
    try:
        return json.loads(result.stdout.strip())
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"Stage '{stage_name}' did not return valid JSON on stdout.\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}\n"
            "Move diagnostic print() calls to stderr."
        ) from exc


def normalize_transcription(result):
    """Prefer RNNT output when available; fall back to CTC or text."""
    if isinstance(result, str):
        return result
    for key in ("text", "rnnt", "transcription_rnnt", "ctc", "transcription_ctc"):
        value = result.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    raise ValueError(
        "Transcription stage must return a non-empty 'text', 'rnnt', or 'ctc' string."
    )


def normalize_text(result, stage_name):
    if isinstance(result, str):
        return result.strip()
    for key in ("text", "translation", "romanized"):
        value = result.get(key)
        if isinstance(value, str):
            return value.strip()
    raise ValueError(
        f"Stage '{stage_name}' must return a string or an object containing "
        "'text', 'translation', or 'romanized'."
    )


def token_list(text):
    # Simple whitespace tokenization; preserves Indic-script tokens.
    return [token for token in text.strip().split() if token]


def build_word_entries(local_text, romanized_text, align_result):
    """
    Convert aligner spans to word-level records.
    Phrase-level alignments are retained by assigning a target phrase to the
    first source token in the span; other source tokens get an empty translation.
    This avoids pretending phrase alignments are exact one-to-one word mappings.
    """
    local_tokens = token_list(local_text)
    romanized_tokens = token_list(romanized_text)

    # Use positional romanization only when token counts match. Otherwise avoid
    # silently assigning the wrong romanized word.
    if len(local_tokens) != len(romanized_tokens):
        romanized_tokens = [""] * len(local_tokens)

    words = [
        {"local": local, "romanized": romanized_tokens[i], "english": ""}
        for i, local in enumerate(local_tokens)
    ]

    if isinstance(align_result, dict):
        alignments = align_result.get("alignments", align_result.get("words", []))
    elif isinstance(align_result, list):
        alignments = align_result
    else:
        alignments = []

    for item in alignments:
        if not isinstance(item, dict):
            continue
        source = str(item.get("source", item.get("local", ""))).strip()
        target = str(item.get("target", item.get("english", ""))).strip()
        start = item.get("source_start")
        end = item.get("source_end")

        # If the aligner provides token indices, use them.
        if isinstance(start, int) and isinstance(end, int) and 0 <= start < len(words):
            words[start]["english"] = target
            continue

        # Otherwise match a source phrase to consecutive local tokens.
        source_parts = token_list(source)
        if not source_parts or not target:
            continue
        for i in range(0, len(local_tokens) - len(source_parts) + 1):
            if local_tokens[i:i + len(source_parts)] == source_parts:
                words[i]["english"] = target
                break

    return words


def main(audio_path: str | Path = AUDIO_PATH) -> dict:
    audio_path = Path(audio_path).expanduser().resolve()

    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    config = load_config()
    
    print("[1/5] Detecting language...")
    detection = run_stage(
        "detect",
        {"audio_path": str(audio_path)},
        config
    )
    
    language = detection.get("language") if isinstance(detection, dict) else detection
    
    if not isinstance(language, str) or not language.strip():
        raise ValueError(f"Could not determine language: {detection!r}")
    
    language = language.strip()
    
    print(f"[2/5] Transcribing audio ({language})...")
    transcription_result = run_stage(
        "transcribe",
        {"audio_path": str(audio_path), "language": language},
        config
    )
    
    local_text = normalize_transcription(transcription_result)
    
    start = (
        float(transcription_result.get("start", 0.0))
        if isinstance(transcription_result, dict)
        else 0.0
    )
    
    end = (
        float(transcription_result.get("end", 0.0))
        if isinstance(transcription_result, dict)
        else 0.0
    )
    
    duration = (
        transcription_result.get("duration")
        if isinstance(transcription_result, dict)
        else None
    )
    
    if duration is None:
        duration = end if end > 0 else 0.0
    
    if end <= start:
        end = float(duration)

    print("[3/5] Translating transcript to English...")
    translation_result = run_stage(
        "translate",
        {"text": local_text, "input_language": language, "output_language": "English"},
        config,
    )
    english_text = normalize_text(translation_result, "translate")

    print("[4/5] Romanizing local transcript...")
    romanized_result = run_stage(
        "romanize", {"text": local_text, "language": language}, config
    )
    romanized_text = normalize_text(romanized_result, "romanize")

    print("[5/5] Aligning local and English text...")
    alignment_result = run_stage(
        "align", {"local": local_text, "english": english_text, "language": language},
        config,
    )
    words = build_word_entries(local_text, romanized_text, alignment_result)

    output = {
        "video": {"language": language, "duration": float(duration)},
        "segments": [{
            "start": float(start),
            "end": float(end),
            "local": {"script": local_text, "romanized": romanized_text},
            "english": english_text,
            "words": words,
        }],
    }

    # output_path = resolve_path(args.output)
    output_path = OUTPUT_PATH.parent / f"{audio_path.parent.name}.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(output, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )
    print(f"Done. JSON saved to: {output_path}")
    return output

# dict_ = {}
# if __name__ == "__main__":
#     try:
#         dict_ = main()
#     except Exception as exc:
#         print(f"ERROR: {exc}", file=sys.stderr)
#         sys.exit(1)
