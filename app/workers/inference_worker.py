import contextlib
import json
import sys
from pathlib import Path
from typing import Any


def detect_language(audio_path: str) -> list[dict[str, Any]]:
    import torch
    from transformers import pipeline

    classifier = pipeline(
        "audio-classification",
        model="ARTPARK-IISc/Vaani-LID_v0",
        trust_remote_code=True,
        device=0 if torch.cuda.is_available() else -1,
    )
    return classifier(audio_path)


def transcribe(audio_path: str, language_code: str) -> str:
    import torch
    import torchaudio
    from transformers import AutoModel

    model = AutoModel.from_pretrained(
        "ai4bharat/indic-conformer-600m-multilingual",
        trust_remote_code=True,
    )
    waveform, sample_rate = torchaudio.load(audio_path)
    waveform = waveform.mean(dim=0, keepdim=True)
    if sample_rate != 16000:
        waveform = torchaudio.transforms.Resample(
            orig_freq=sample_rate,
            new_freq=16000,
        )(waveform)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = model.to(device)
    model.eval()
    waveform = waveform.to(device)
    with torch.no_grad():
        transcription = model(waveform, language_code, "ctc")

    if not isinstance(transcription, str):
        raise TypeError(
            "Indic Conformer returned an unexpected transcription type: "
            f"{type(transcription).__name__}"
        )
    return transcription


def romanize(text: str, language_code: str) -> str:
    project_root = Path(__file__).resolve().parents[3]
    xlit_path = project_root / "IndicXlit" / "inference" / "python"
    if not xlit_path.is_dir():
        raise FileNotFoundError(f"IndicXlit source directory not found: {xlit_path}")
    sys.path.insert(0, str(xlit_path))

    from xlit_translit import Model

    model = Model(5, 1)
    results = model.translate_word(text, language_code)
    if not results or not isinstance(results[0], str):
        raise ValueError("IndicXlit returned no romanized text.")
    return results[0]


def translate(
    text: str,
    source_language: str,
    target_language: str,
) -> str:
    import torch
    from IndicTransToolkit.processor import IndicProcessor
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model_name = "ai4bharat/indictrans2-indic-en-1B"
    tokenizer = AutoTokenizer.from_pretrained(
        model_name,
        trust_remote_code=True,
    )
    model = AutoModelForSeq2SeqLM.from_pretrained(
        model_name,
        trust_remote_code=True,
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
    ).to(device)
    model.eval()
    processor = IndicProcessor(inference=True)
    batch = processor.preprocess_batch(
        [text],
        src_lang=source_language,
        tgt_lang=target_language,
    )
    inputs = tokenizer(
        batch,
        truncation=True,
        padding="longest",
        return_tensors="pt",
        return_attention_mask=True,
    )
    inputs = {key: value.to(device) for key, value in inputs.items()}
    with torch.no_grad():
        generated_tokens = model.generate(
            **inputs,
            use_cache=False,
            min_length=0,
            max_length=256,
            num_beams=5,
            num_return_sequences=1,
        )

    generated_text = tokenizer.batch_decode(
        generated_tokens,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=True,
    )
    translations = processor.postprocess_batch(
        generated_text,
        lang=target_language,
    )
    return translations[0]


def tokenize(text: str) -> list[str]:
    return text.strip().split()


def create_spans(tokens: list[str], max_words: int = 4) -> list[dict[str, Any]]:
    spans = []
    for start in range(len(tokens)):
        for length in range(1, max_words + 1):
            end = start + length
            if end > len(tokens):
                break
            spans.append(
                {
                    "start": start,
                    "end": end,
                    "text": " ".join(tokens[start:end]),
                }
            )
    return spans


def align(source: str, target: str) -> list[dict[str, Any]]:
    import torch
    from sentence_transformers import SentenceTransformer

    source_spans = create_spans(tokenize(source))
    target_spans = create_spans(tokenize(target))
    if not source_spans or not target_spans:
        return []

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer(
        "l3cube-pune/indic-sentence-similarity-sbert",
        device=device,
    )
    source_embeddings = model.encode(
        [span["text"] for span in source_spans],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    target_embeddings = model.encode(
        [span["text"] for span in target_spans],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    similarity_matrix = source_embeddings @ target_embeddings.T

    candidates = []
    for source_index, source_span in enumerate(source_spans):
        for target_index, target_span in enumerate(target_spans):
            score = float(similarity_matrix[source_index][target_index])
            if score >= 0.45:
                candidates.append(
                    {
                        "source_start": source_span["start"],
                        "source_end": source_span["end"],
                        "source": source_span["text"],
                        "target_start": target_span["start"],
                        "target_end": target_span["end"],
                        "target": target_span["text"],
                        "score": score,
                    }
                )

    candidates.sort(key=lambda item: item["score"], reverse=True)
    selected = []
    used_source = set()
    used_target = set()
    for candidate in candidates:
        source_positions = set(
            range(candidate["source_start"], candidate["source_end"])
        )
        target_positions = set(
            range(candidate["target_start"], candidate["target_end"])
        )
        if source_positions & used_source or target_positions & used_target:
            continue
        selected.append(candidate)
        used_source.update(source_positions)
        used_target.update(target_positions)

    selected.sort(key=lambda item: item["source_start"])
    return selected


OPERATIONS = {
    "detect_language": detect_language,
    "transcribe": transcribe,
    "romanize": romanize,
    "translate": translate,
    "align": align,
}


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in OPERATIONS:
        raise ValueError("Expected one supported inference operation.")

    payload = json.load(sys.stdin)
    operation = OPERATIONS[sys.argv[1]]
    with contextlib.redirect_stdout(sys.stderr):
        result = operation(**payload)
    sys.stdout.write(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
