# from typing import List

# from openai import OpenAI
# from pydantic import BaseModel


# class SegmentTranslation(BaseModel):

#     segment_index: int

#     local_text: str

#     english_text: str

#     romanized_text: str


# class TranslationResult(BaseModel):

#     language_code: str

#     segments: List[SegmentTranslation]


# class TranslationService:

#     def __init__(self):

#         self.client = OpenAI()

#     def process(
#         self,
#         language_name: str,
#         transcript: str,
#     ) -> TranslationResult:

#         prompt = f"""
# You are a language-learning assistant.

# The spoken language is believed to be:
# {language_name}

# Given the transcript below, produce:

# 1. The original local-language text.
# 2. An accurate English translation.
# 3. Romanization using Latin characters so an English speaker
#    can understand how the local language is pronounced.

# Do not translate the romanization.
# Do not invent sentences.
# Preserve the meaning of the original speech.

# Transcript:
# {transcript}
# """

#         response = self.client.responses.parse(
#             model="gpt-5.6-luna",
#             input=prompt,
#             text_format=TranslationResult,
#         )

#         return response.output_parsed