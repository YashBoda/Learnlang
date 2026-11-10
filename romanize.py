import sys
import os
import logging

logging.disable(logging.CRITICAL)

sys.path.insert(
    0,
    r"C:\Users\yash\Desktop\LearnLang\IndicXlit\inference\python"
)

from xlit_translit import Model

model = Model(5, 1)

result = model.translate_word("दिल्ली की महिलाओं के प्रोटेस्ट में नारे लग रहे हैं", "hi")

print(result)

# {
#   "Assamese": "as",
#   "Bengali": "bn",
#   "Bodo": "brx",
#   "Konkani": "gom",
#   "Gujarati": "gu",
#   "Hindi": "hi",
#   "Kannada": "kn",
#   "Kashmiri": "ks",
#   "Maithili": "mai",
#   "Malayalam": "ml",
#   "Manipuri": "mni",
#   "Marathi": "mr",
#   "Nepali": "ne",
#   "Odia": "or",
#   "Punjabi": "pa",
#   "Sanskrit": "sa",
#   "Sindhi": "sd",
#   "Sinhala": "si",
#   "Tamil": "ta",
#   "Telugu": "te",
#   "Urdu": "ur"
# }