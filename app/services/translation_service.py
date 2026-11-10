from app.config import settings
from app.services.venv_runner import run_inference


INDIC_TRANS2_CODES = {
    "as": "asm_Beng",
    "bn": "ben_Beng",
    "brx": "brx_Deva",
    "doi": "doi_Deva",
    "gu": "guj_Gujr",
    "hi": "hin_Deva",
    "kn": "kan_Knda",
    "ks": "kas_Arab",
    "mai": "mai_Deva",
    "ml": "mal_Mlym",
    "mni": "mni_Beng",
    "mr": "mar_Deva",
    "ne": "npi_Deva",
    "or": "ory_Orya",
    "pa": "pan_Guru",
    "sa": "san_Deva",
    "sat": "sat_Olck",
    "sd": "snd_Arab",
    "ta": "tam_Taml",
    "te": "tel_Telu",
    "ur": "urd_Arab",
}


class TranslationService:
    def translate(self, text: str, language_code: str) -> str:
        try:
            source_language = INDIC_TRANS2_CODES[language_code]
        except KeyError as exc:
            raise ValueError(
                f"IndicTrans2 does not support language code: {language_code}"
            ) from exc

        result = run_inference(
            settings.indic_trans2_python,
            "translate",
            {
                "text": text,
                "source_language": source_language,
                "target_language": "eng_Latn",
            },
        )
        if not isinstance(result, str) or not result.strip():
            raise ValueError("IndicTrans2 returned an empty translation.")
        return result.strip()