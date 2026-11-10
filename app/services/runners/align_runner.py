"""L3Cube Indic-English phrase alignment adapter."""
import contextlib
import json
import re
import sys

def main():
    request = json.loads(sys.stdin.read())
    local_text = request["local"]
    english_text = request["english"]

    if not local_text.strip() or not english_text.strip():
        raise ValueError("Both 'local' and 'english' text are required.")

    import torch
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity

    device = "cuda" if torch.cuda.is_available() else "cpu"
    with contextlib.redirect_stdout(sys.stderr):
        model = SentenceTransformer(
            "l3cube-pune/indic-sentence-similarity-sbert",
            device=device,
        )

        def tokenize(text):
            return text.strip().split()

        def create_spans(tokens, max_words=4):
            spans = []
            for start in range(len(tokens)):
                for length in range(1, max_words + 1):
                    end = start + length
                    if end > len(tokens):
                        break
                    spans.append({
                        "start": start, "end": end,
                        "text": " ".join(tokens[start:end])
                    })
            return spans

        local_tokens = tokenize(local_text)
        english_tokens = tokenize(english_text)
        local_spans = create_spans(local_tokens)
        english_spans = create_spans(english_tokens)

        local_embeddings = model.encode(
            [span["text"] for span in local_spans],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        english_embeddings = model.encode(
            [span["text"] for span in english_spans],
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        scores = cosine_similarity(local_embeddings, english_embeddings)

    candidates = []
    threshold = float(request.get("threshold", 0.45))
    for i, source_span in enumerate(local_spans):
        for j, target_span in enumerate(english_spans):
            score = float(scores[i][j])
            if score >= threshold:
                candidates.append({
                    "source_start": source_span["start"],
                    "source_end": source_span["end"],
                    "source": source_span["text"],
                    "target_start": target_span["start"],
                    "target_end": target_span["end"],
                    "target": target_span["text"],
                    "score": score,
                })

    # Greedy non-overlapping selection, highest similarity first.
    candidates.sort(key=lambda item: item["score"], reverse=True)
    selected = []
    used_source = set()
    used_target = set()
    for candidate in candidates:
        source_positions = set(range(candidate["source_start"], candidate["source_end"]))
        target_positions = set(range(candidate["target_start"], candidate["target_end"]))
        if source_positions & used_source or target_positions & used_target:
            continue
        selected.append(candidate)
        used_source.update(source_positions)
        used_target.update(target_positions)

    selected.sort(key=lambda item: item["source_start"])
    print(json.dumps({"alignments": selected}, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"align_runner error: {exc}", file=sys.stderr)
        sys.exit(1)
