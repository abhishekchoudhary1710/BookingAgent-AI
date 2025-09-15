"""Speech-to-text and text-to-speech integration using various providers."""

from typing import Optional, BinaryIO
from pathlib import Path
import tempfile
from pydantic import BaseModel
from gtts import gTTS
import speech_recognition as sr
from dotenv import load_dotenv
import os

load_dotenv()

class SpeechResult(BaseModel):
    """Result of speech processing."""
    success: bool
    text: Optional[str] = None
    audio_path: Optional[str] = None
    error_message: Optional[str] = None

class SpeechSystem:
    """Speech processing system using various providers."""

    def __init__(self):
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        
        # Configure speech-to-text providers
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.whisper_api_key = os.getenv("OPENAI_API_KEY")
        
        # Set default language
        self.language = "en"

        # Use test mode by default
        self.test_mode = True

    async def speech_to_text(
        self,
        audio_file: BinaryIO,
        provider: str = "google",  # google, whisper, or vosk
        language: Optional[str] = None
    ) -> SpeechResult:
        """Convert speech to text using specified provider."""
        try:
            if self.test_mode:
                return self._mock_speech_to_text()

            # Load audio file
            with sr.AudioFile(audio_file) as source:
                audio = self.recognizer.record(source)

            text = ""
            if provider == "google":
                if self.google_api_key:
                    text = self.recognizer.recognize_google_cloud(
                        audio,
                        credentials_json=self.google_api_key,
                        language=language or self.language
                    )
                else:
                    # Use free API (limited requests)
                    text = self.recognizer.recognize_google(
                        audio,
                        language=language or self.language
                    )
            elif provider == "whisper":
                text = self.recognizer.recognize_whisper(
                    audio,
                    api_key=self.whisper_api_key,
                    language=language or self.language
                )
            elif provider == "vosk":
                # Vosk is offline, good for development
                text = self.recognizer.recognize_vosk(audio)

            return SpeechResult(
                success=True,
                text=text
            )

        except Exception as e:
            return SpeechResult(
                success=False,
                error_message=str(e)
            )

    async def text_to_speech(
        self,
        text: str,
        language: Optional[str] = None,
        output_file: Optional[str] = None
    ) -> SpeechResult:
        """Convert text to speech using gTTS."""
        try:
            if self.test_mode:
                return self._mock_text_to_speech()

            # Create gTTS object
            tts = gTTS(
                text=text,
                lang=language or self.language,
                slow=False
            )

            # Save to temporary file if no output file specified
            if not output_file:
                temp_dir = tempfile.gettempdir()
                output_file = str(Path(temp_dir) / "tts_output.mp3")

            # Save audio file
            tts.save(output_file)

            return SpeechResult(
                success=True,
                audio_path=output_file
            )

        except Exception as e:
            return SpeechResult(
                success=False,
                error_message=str(e)
            )

    def _mock_speech_to_text(self) -> SpeechResult:
        """Generate mock speech-to-text result for development/testing."""
        return SpeechResult(
            success=True,
            text="Book me a flight from New York to London next week"
        )

    def _mock_text_to_speech(self) -> SpeechResult:
        """Generate mock text-to-speech result for development/testing."""
        return SpeechResult(
            success=True,
            audio_path="/tmp/mock_tts_output.mp3"
        )

    def set_language(self, language_code: str) -> None:
        """Set the default language for speech processing."""
        self.language = language_code

    async def transcribe_microphone(
        self,
        duration: int = 5,
        provider: str = "google",
        language: Optional[str] = None
    ) -> SpeechResult:
        """Transcribe speech from microphone."""
        try:
            if self.test_mode:
                return self._mock_speech_to_text()

            with sr.Microphone() as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source)
                
                # Record audio
                print("Listening...")
                audio = self.recognizer.listen(
                    source,
                    timeout=duration,
                    phrase_time_limit=duration
                )

                # Convert to text using specified provider
                text = ""
                if provider == "google":
                    if self.google_api_key:
                        text = self.recognizer.recognize_google_cloud(
                            audio,
                            credentials_json=self.google_api_key,
                            language=language or self.language
                        )
                    else:
                        text = self.recognizer.recognize_google(
                            audio,
                            language=language or self.language
                        )
                elif provider == "whisper":
                    text = self.recognizer.recognize_whisper(
                        audio,
                        api_key=self.whisper_api_key,
                        language=language or self.language
                    )
                elif provider == "vosk":
                    text = self.recognizer.recognize_vosk(audio)

                return SpeechResult(
                    success=True,
                    text=text
                )

        except Exception as e:
            return SpeechResult(
                success=False,
                error_message=str(e)
            )