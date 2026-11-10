# LearnLang runner adapters

These runner scripts implement the JSON stdin/stdout contract expected by `main.py`.

## Install location
Copy the `runners` directory into:
`C:\Users\yash\Desktop\LearnLang\runners`

## Contract
Each runner is started as:
`<venv-python> runners\<stage>_runner.py --json-stdin`

It reads one JSON object from stdin and prints one JSON object to stdout. Diagnostics go to stderr.

## Stage inputs
- detect: `{"audio_path": "..."}`
- transcribe: `{"audio_path": "...", "language": "Kannada"}`
- translate: `{"text": "...", "input_language": "Kannada", "output_language": "English"}`
- romanize: `{"text": "...", "language": "Kannada"}`
- align: `{"local": "...", "english": "...", "language": "Kannada"}`

## Notes before running
1. Update `config.json` so each stage points to the correct Python executable.
2. The translation runner expects `IndicTransToolkit` to be installed in the selected environment.
3. The romanization runner expects `IndicXlit/inference/python/xlit_translit.py` under the LearnLang root.
4. The alignment runner expects `sentence-transformers` and `scikit-learn` in its selected environment.
5. Vaani labels can vary by model version. If its returned labels are not plain language names/codes, adjust `normalize_label` in `detect_runner.py`.
6. The transcriber reports the entire file as one segment. The model code supplied so far does not produce word timestamps or multiple segment timestamps.
7. For long audio, the 1B translation model may have input/output length limits; chunking should be added if needed.
