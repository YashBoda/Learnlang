"""IndicTrans2 Indic-to-English translation adapter."""
import contextlib
import json
import sys

LANGUAGE_TO_CODE = {
    "Assamese": "asm_Beng", "Bengali": "ben_Beng", "Bodo": "brx_Deva",
    "Dogri": "doi_Deva", "English": "eng_Latn", "Konkani": "gom_Deva",
    "Gujarati": "guj_Gujr", "Hindi": "hin_Deva", "Kannada": "kan_Knda",
    "Kashmiri (Arabic)": "kas_Arab", "Kashmiri (Devanagari)": "kas_Deva",
    "Maithili": "mai_Deva", "Malayalam": "mal_Mlym", "Marathi": "mar_Deva",
    "Manipuri (Bengali)": "mni_Beng", "Manipuri (Meitei)": "mni_Mtei",
    "Nepali": "npi_Deva", "Odia": "ory_Orya", "Punjabi": "pan_Guru",
    "Sanskrit": "san_Deva", "Santali": "sat_Olck",
    "Sindhi (Arabic)": "snd_Arab", "Sindhi (Devanagari)": "snd_Deva",
    "Tamil": "tam_Taml", "Telugu": "tel_Telu", "Urdu": "urd_Arab",
}

def main():
    request = json.loads(sys.stdin.read())
    text = request["text"]
    input_language = request["input_language"]
    output_language = request.get("output_language", "English")

    if not text.strip():
        raise ValueError("Translation input text is empty.")
    if input_language not in LANGUAGE_TO_CODE:
        raise ValueError(f"Unsupported translation language: {input_language!r}")
    if output_language not in LANGUAGE_TO_CODE:
        raise ValueError(f"Unsupported output language: {output_language!r}")

    import torch
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
    from IndicTransToolkit.processor import IndicProcessor

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model_name = "ai4bharat/indictrans2-indic-en-1B"

    with contextlib.redirect_stdout(sys.stderr):
        tokenizer = AutoTokenizer.from_pretrained(
            model_name, trust_remote_code=True
        )
        model = AutoModelForSeq2SeqLM.from_pretrained(
            model_name,
            trust_remote_code=True,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        ).to(device)
        model.eval()
        processor = IndicProcessor(inference=True)

        sentences = [text]
        batch = processor.preprocess_batch(
            sentences,
            src_lang=LANGUAGE_TO_CODE[input_language],
            tgt_lang=LANGUAGE_TO_CODE[output_language],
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
            generated = model.generate(
                **inputs,
                use_cache=False,
                min_length=0,
                max_length=256,
                num_beams=5,
                num_return_sequences=1,
            )
        decoded = tokenizer.batch_decode(
            generated,
            skip_special_tokens=True,
            clean_up_tokenization_spaces=True,
        )
        translations = processor.postprocess_batch(
            decoded, lang=LANGUAGE_TO_CODE[output_language]
        )

    translation = translations[0] if translations else ""
    print(json.dumps({"text": translation}, ensure_ascii=False))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"translate_runner error: {exc}", file=sys.stderr)
        sys.exit(1)
