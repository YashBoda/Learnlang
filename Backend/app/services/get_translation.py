import json
import base64
import mimetypes
from pathlib import Path
from dotenv import load_dotenv
import os
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
# import import_ipynb
import subprocess
# from DownloadVideo import download_reel
from app.services.media_service import MediaService
from app.config import settings

try:
    load_dotenv()

    # google_key = os.getenv("GEMINI_API_KEY_2_2")
    google_key = settings.gemini_api_key_2_2

    if not google_key:
        raise ValueError("GEMINI_API_KEY_2_2 is not set")
    else:
        print(f'\n\n\ngoogle_key : {google_key}')

except Exception as e:
    print(f"Error loading Gemini API key: {e}")

# print(f'\n\n\ngoogle_key : {google_key}')

def process_local_file(file_path: str) -> dict:
    """
    Process a local file and return it in the format required for Google Generative AI.

    Args:
        file_path (str): Path to the local file

    Returns:
        dict: A dictionary containing:
            - type: The content type ('image', 'video', 'audio', or 'file')
            - base64: Base64 encoded file content
            - mime_type: MIME type of the file

    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If the MIME type cannot be determined
    """
    # Verify file exists
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    # Determine MIME type
    file_name = path.name
    mime_type = mimetypes.guess_type(file_path)[0]
    if mime_type is None:
        raise ValueError(f"Could not determine MIME type for: {file_path}")

    # Read and encode file
    with open(file_path, "rb") as file:
        file_bytes = file.read()
        file_base64 = base64.b64encode(file_bytes).decode("utf-8")

    # Determine content type based on MIME type
    if mime_type.startswith("image/"):
        content_type = "image"
    elif mime_type.startswith("video/"):
        content_type = "video"
    elif mime_type.startswith("audio/"):
        content_type = "audio"
    else:
        # Default to "file" for PDFs and other documents
        content_type = "file"

    return {
        "type": content_type,
        "base64": file_base64,
        "mime_type": mime_type,
        "file_name" : file_name
    }

def get_translation(url):

    media_service = MediaService()
    video_path_local, audio_path_local, shortcode = media_service.download_reel(url)
    
    base_path = os.getcwd()
    
    video_path = os.path.join(base_path, video_path_local)
    audio_path = os.path.join(base_path, audio_path_local)
    print(f' video_path : {video_path}')
    print(f' audio_path : {audio_path}')
    
    media_service.extract_audio(video_path, audio_path)
    
    audio_content = process_local_file(audio_path)
    
    for key in audio_content.keys():
        print(f'Length of {key} : {len(audio_content[key])}')
    
    prompt = HumanMessage(
        content=[
            {
                "type" : "text",
                "text" : """
        You are an Indian-language learning assistant specialized in speech transcription, transliteration/romanization, translation, and word-level language analysis.
        
        Analyze the provided audio and return a structured JSON representation that helps an English-speaking learner understand the spoken Indian language.
        
        TASK
        
        From the provided audio:
        
        1. Identify the primary spoken Indian language.
        
        2. Determine the approximate audio duration in seconds.
        
        3. Detect all meaningful spoken segments in the audio.
        
        4. Transcribe the spoken language in its ORIGINAL native script.
        
        5. Romanize/transliterate the original native-script transcription into Latin/English characters so an English-speaking learner can understand how the words are written and pronounced.
        
        6. Translate each spoken segment into natural English.
        
        7. Break each spoken segment into individual words and provide:
        
           * the original local-language word
           * its romanized/transliterated form
           * its contextual English meaning
        
        8. Preserve accurate timestamps for every spoken segment.
        
        9. Ignore background music, instrumental sounds, silence, and non-speech sounds unless they are important for understanding the spoken language.
        
        10. Do not invent speech that cannot be heard confidently.
        
        IMPORTANT LANGUAGE RULES
        
        Detect the actual language spoken in the audio.
        
        Use the correct native script for the detected language.
        
        Do NOT translate the local speech directly into English and then back-translate it into the local language.
        
        The "script" field must represent what was actually spoken, as accurately as possible.
        
        The "romanized" field must be a transliteration of the ORIGINAL local-language script, not an English pronunciation of the translation.
        
        Preserve meaningful grammatical particles, auxiliary verbs, suffixes, and other words when performing word-level analysis.
        
        The English translation should convey the actual meaning naturally rather than translating word-for-word unnaturally.
        
        If a local word has multiple possible English meanings, choose the meaning appropriate to the context.
        
        If the speech is ambiguous or unclear, make the best evidence-based transcription and reflect the uncertainty through the transcription itself rather than inventing missing content.
        
        Do not hallucinate missing words.
        
        If a portion of the audio contains speech that cannot be understood reliably, do not fabricate a transcription for that portion.
        
        ROMANIZATION RULES
        
        Use a consistent Latin transliteration system appropriate for the detected language.
        
        Prefer a linguistically meaningful transliteration that preserves important vowel and consonant distinctions.
        
        For example, for Kannada:
        
        Kannada:
        ನೀವು ಹೇಗಿದ್ದೀರಾ?
        
        Romanized:
        Nīvu hēgiddīrā?
        
        Do NOT use arbitrary English phonetic spelling such as:
        
        Neevu hegiddira?
        
        The romanized text must be derived directly from the original native-script transcription.
        
        The romanization must preserve important distinctions such as:
        
        * long and short vowels
        * retroflex and dental consonants where applicable
        * aspirated consonants where applicable
        * nasal sounds where applicable
        * other language-specific phonetic distinctions represented by the chosen transliteration system
        
        TIMESTAMPS
        
        For every spoken segment provide:
        
        "start": start time in seconds
        
        "end": end time in seconds
        
        Timestamps must refer to the position of the speech within the provided audio.
        
        They should correspond as closely as possible to when the speech actually begins and ends.
        
        Do not create timestamps based on arbitrary fixed intervals.
        
        WORD ALIGNMENT
        
        For every segment, provide a "words" array.
        
        Each word object must contain:
        
        "local": original word in the native script
        
        "romanized": romanized/transliterated version of that word
        
        "english": contextual English meaning
        
        Keep the word ordering consistent with the spoken language.
        
        The relationship should be:
        
        LOCAL → ROMANIZED → ENGLISH
        
        For example:
        
        Local:
        ನೀವು ಹೇಗಿದ್ದೀರಾ?
        
        Romanized:
        Nīvu hēgiddīrā?
        
        English:
        How are you?
        
        Word breakdown:
        
        ನೀವು → Nīvu → you
        
        ಹೇಗಿದ್ದೀರಾ → hēgiddīrā → how are
        
        AUDIO ANALYSIS RULES
        
        Analyze only the audio provided as input.
        
        Do not assume the language from the filename, file metadata, previous context, or any external information.
        
        Determine the language from the actual spoken content.
        
        If multiple Indian languages are spoken, identify the primary language based on the dominant spoken content.
        
        If another language is used briefly within the audio, preserve those words accurately when they form part of the spoken sentence.
        
        Distinguish speech from background music, environmental sounds, and other non-speech audio.
        
        If multiple speakers are present, combine their speech into chronological segments unless speaker identification is explicitly required by the output schema.
        
        Do not add speaker labels because they are not part of the required schema.
        
        If there is silence or non-speech audio, do not create a segment for it.
        
        OUTPUT FORMAT
        
        Return ONLY valid JSON.
        
        Do not include Markdown, code fences, explanations, comments, introductory text, conclusions, or additional fields outside the schema.
        
        Use exactly this top-level structure:
        
        {
        "video": {
        "language": "string",
        "duration": 0.0
        },
        "segments": [
        {
        "start": 0.0,
        "end": 0.0,
        "local": {
        "script": "string",
        "romanized": "string"
        },
        "english": "string",
        "words": [
        {
        "local": "string",
        "romanized": "string",
        "english": "string"
        }
        ]
        }
        ]
        }
        
        IMPORTANT SCHEMA NOTE
        
        The input is AUDIO, not video.
        
        However, the top-level field "video" must remain exactly as specified above for compatibility with the application schema.
        
        Therefore:
        
        "video.language" = detected spoken language
        
        "video.duration" = duration of the provided audio in seconds
        
        Do not rename the "video" field.
        
        EXAMPLE
        
        For spoken Kannada audio:
        
        {
        "video": {
        "language": "Kannada",
        "duration": 32.4
        },
        "segments": [
        {
        "start": 0.00,
        "end": 3.82,
        "local": {
        "script": "ನೀವು ಹೇಗಿದ್ದೀರಾ?",
        "romanized": "Nīvu hēgiddīrā?"
        },
        "english": "How are you?",
        "words": [
        {
        "local": "ನೀವು",
        "romanized": "Nīvu",
        "english": "you"
        },
        {
        "local": "ಹೇಗಿದ್ದೀರಾ",
        "romanized": "hēgiddīrā",
        "english": "how are"
        }
        ]
        }
        ]
        }
        
        FINAL VALIDATION
        
        Before returning the response, verify that:
        
        1. The response is valid JSON.
        2. There is no Markdown surrounding the JSON.
        3. "video.language" is the detected spoken language.
        4. "video.duration" is the duration of the provided audio in seconds.
        5. Every segment has valid "start" and "end" timestamps.
        6. "start" is less than "end" for every segment.
        7. Every segment contains native-script transcription.
        8. Every segment contains romanization.
        9. Every segment contains an English translation.
        10. Every segment contains a "words" array.
        11. Every word contains "local", "romanized", and "english".
        12. The word order matches the spoken local-language sentence.
        13. Romanization is derived from the local-language text, not from English.
        14. Timestamps correspond to the actual speech in the audio.
        15. Background music, silence, and non-speech sounds are not incorrectly transcribed as speech.
        16. Do not add information that cannot reasonably be obtained from the audio.
        17. Do not hallucinate unclear or missing speech.
        18. Return ONLY the JSON object.
    
        """},
        audio_content
        ]
    )
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        api_key=google_key,
        temperature=0
    )
    
    response = llm.invoke([prompt])
    
    translated_json = response.content[0]['text']
    
    translated_json = json.loads(translated_json)
    
    response_path = Path(base_path) / f"LLM Outputs/{shortcode}/response.json"
    
    response_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(response_path, "w", encoding="utf-8") as f:
        json.dump(translated_json, f, indent=4, ensure_ascii=False)
    
    print(f"input_tokens : {response.usage_metadata['input_tokens']}")
    
    print(f"output_tokens : {response.usage_metadata['output_tokens']}")
    
    print(f"total_tokens : {response.usage_metadata['total_tokens']}")
    
    # print("Romanized kannada : \n")
    # for segment in translated_json['segments']:
    #     print(f'Start : {segment['start']} to End {segment['end']} :: {segment['local']['romanized']}')
    #     # print(segment['local']['romanized'])
    
    # print("translated kannada : \n")
    # for segment in translated_json['segments']:
    #     # print(f'Start : {segment['start']} to End {segment['end']} :: ')
    #     print(segment['local']['romanized'])
    #     print(segment['english'], end='\n\n')

    print(f'Response JSON stored at : {response_path}')
    return response_path, translated_json

if __name__ == "__main__":
    url = "https://www.instagram.com/reel/DaDNUKzhY6R/?stkn=dnRjcnUzYXRvdXI1"
    get_translation(url)