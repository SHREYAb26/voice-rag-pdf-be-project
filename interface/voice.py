"""
interface/voice.py
------------------
Voice I/O:
  - Mic capture via streamlit-mic-recorder (browser-based)
  - Transcription via Groq Whisper API
  - TTS via gTTS
"""

import io
import os
import tempfile
from typing import Optional

import streamlit as st

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


def render_voice_input() -> Optional[str]:
    """
    Render mic recorder widget and transcribe via Groq Whisper.
    """
    from streamlit_mic_recorder import mic_recorder

    # Open semantic block wrapping container to handle layout accents
    st.markdown('<div class="voice-wrapper">', unsafe_allow_html=True)
    st.markdown('<h4 style="margin-top:0;">Voice Input</h4>', unsafe_allow_html=True)

    audio = mic_recorder(
        start_prompt="Start Recording",
        stop_prompt="Stop & Transcribe",
        just_once=True,
        key="mic_groq",
    )

    st.markdown('</div>', unsafe_allow_html=True)

    if not audio or not audio.get("bytes"):
        return None

    audio_bytes = audio["bytes"]
    audio_format = audio.get("format", "webm")

    st.info("Audio captured.")

    return _transcribe_with_groq(audio_bytes, audio_format)


def _transcribe_with_groq(audio_bytes: bytes, audio_format: str = "webm") -> Optional[str]:
    """
    Transcribe audio using Groq Whisper.
    """
    import time

    if not config.GROQ_API_KEY:
        st.error("GROQ_API_KEY is not set.")
        return None

    try:
        from groq import Groq

        client = Groq(api_key=config.GROQ_API_KEY)

        mime_map = {
            "webm": "audio/webm",
            "wav": "audio/wav",
            "ogg": "audio/ogg",
            "mp3": "audio/mpeg",
        }

        mime_type = mime_map.get(audio_format.lower(), "application/octet-stream")

        t1 = time.time()

        with tempfile.NamedTemporaryFile(
            suffix=f".{audio_format}",
            delete=False
        ) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            with open(tmp_path, "rb") as f:
                transcription = client.audio.transcriptions.create(
                    model="whisper-large-v3-turbo",
                    file=(f"audio.{audio_format}", f, mime_type),
                    response_format="verbose_json",
                    language="en",
                )

            t2 = time.time()

            st.caption(f"Transcribed in {t2 - t1:.2f}s")

            text = (
                transcription.text.strip()
                if hasattr(transcription, "text")
                else str(transcription).strip()
            )

            if text:
                st.success(f"You said: *{text}*")
                return text

            st.warning("No speech detected.")
            return None

        finally:
            os.unlink(tmp_path)

    except Exception as exc:
        st.error(f"Transcription failed: {exc}")
        return None


def text_to_speech(text: str, lang: str = "en") -> Optional[bytes]:
    """
    Convert text to MP3 bytes using gTTS.
    """
    if not text.strip():
        return None

    try:
        from gtts import gTTS

        tts = gTTS(text=text, lang=lang, slow=False)

        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)

        return buf.read()

    except Exception as exc:
        st.warning(f"Audio generation failed: {exc}")
        return None


def play_audio(audio_bytes: bytes, autoplay: bool = True) -> None:
    """
    Play MP3 in Streamlit.
    """
    if audio_bytes:
        st.audio(audio_bytes, format="audio/mp3", autoplay=autoplay)


def speak_response(text: str, lang: str = "en", autoplay: bool = True) -> None:
    """
    Generate speech and immediately play it.
    """
    audio = text_to_speech(text, lang)

    if audio:
        play_audio(audio, autoplay)