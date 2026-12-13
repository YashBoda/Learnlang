# from pathlib import Path

# from openai import OpenAI


# class TranscriptionService:

#     def __init__(self):
#         self.client = OpenAI()

#     def transcribe(
#         self,
#         audio_path: Path,
#     ):

#         with open(audio_path, "rb") as audio:

#             result = self.client.audio.transcriptions.create(
#                 model="gpt-4o-transcribe",
#                 file=audio,
#             )

#         return result