import os
from openai import OpenAI

class VoiceService:
    def __init__(self):
        # We'll use OpenAI Whisper via the OpenAI client
        # Requires OPENAI_API_KEY in environment
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def transcribe_audio(self, audio_file_path: str) -> str:
        """
        Transcribes audio from WhatsApp (ogg/mp4/mp3) to text using Whisper.
        """
        try:
            with open(audio_file_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="whisper-1", 
                    file=audio_file
                )
                return transcript.text
        except Exception as e:
            return f"Transcription error: {str(e)}"

voice_service = VoiceService()
