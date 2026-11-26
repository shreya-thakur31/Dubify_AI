"""
AI Voice Generation Module - Dubify AI
======================================
Generates high quality Hindi speech from translated dialogue segments using gTTS,
handling Unicode script rendering, audio caching, and format conversion.
"""

import os
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable
from gtts import gTTS
import pydub
from pydub import AudioSegment


class VoiceGenerator:
    """Generates synthetic speech for dialogue segments using gTTS."""

    def __init__(self, target_lang: str = "hi", slow: bool = False):
        self.target_lang = target_lang
        self.slow = slow

        # Discover ffmpeg/ffprobe for pydub
        candidates = [
            Path.cwd() / ".tools" / "bin",
            Path(__file__).resolve().parent.parent / ".tools" / "bin",
            Path(__file__).resolve().parent.parent.parent / ".tools" / "bin",
            Path(__file__).resolve().parent / ".tools" / "bin",
        ]
        for c in candidates:
            ff = c / "ffmpeg"
            fp = c / "ffprobe"
            if ff.is_file() and os.access(ff, os.X_OK):
                AudioSegment.converter = str(ff)
                AudioSegment.ffmpeg = str(ff)
            if fp.is_file() and os.access(fp, os.X_OK):
                AudioSegment.ffprobe = str(fp)
            if getattr(AudioSegment, "converter", None) and getattr(AudioSegment, "ffprobe", None):
                break

    def generate_segment_audio(
        self,
        text: str,
        output_file_path: str,
        lang: Optional[str] = None
    ) -> float:
        """
        Generate audio for a single dialogue line and return its duration in seconds.
        """
        clean_text = text.strip()
        if not clean_text:
            # Produce 0.5s of silent audio if text is empty
            silence = AudioSegment.silent(duration=500)
            silence.export(output_file_path, format="wav")
            return 0.5

        target_language = lang or self.target_lang
        out_path = Path(output_file_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        temp_mp3 = out_path.with_suffix(".temp.mp3")

        try:
            # Generate speech via gTTS
            tts = gTTS(text=clean_text, lang=target_language, slow=self.slow)
            tts.save(str(temp_mp3))

            # Convert to standard WAV using pydub for precise sample alignment
            audio_segment = AudioSegment.from_file(str(temp_mp3))
            audio_segment.export(str(out_path), format="wav")
            duration_sec = len(audio_segment) / 1000.0

            if temp_mp3.exists():
                temp_mp3.unlink()

            return round(duration_sec, 2)
        except Exception as e:
            if temp_mp3.exists():
                temp_mp3.unlink()
            raise RuntimeError(f"Voice generation failed for text '{clean_text[:30]}...': {e}")

    def generate_all_dialogues(
        self,
        segments: List[Dict[str, Any]],
        output_dir: str,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> List[Dict[str, Any]]:
        """
        Generate audio files for all translated segments.
        Updates each segment with `audio_path` and `generated_duration`.
        """
        out_dir_path = Path(output_dir)
        out_dir_path.mkdir(parents=True, exist_ok=True)

        total = len(segments)
        updated_segments = []

        for idx, seg in enumerate(segments):
            text_to_speak = seg.get("translated_text") or seg.get("original_text", "")
            seg_id = seg.get("id", f"seg_{idx+1:04d}")
            seg_audio_file = out_dir_path / f"{seg_id}_voice.wav"

            duration = self.generate_segment_audio(text_to_speak, str(seg_audio_file))

            seg_copy = dict(seg)
            seg_copy["audio_path"] = str(seg_audio_file.resolve())
            seg_copy["generated_duration"] = duration
            updated_segments.append(seg_copy)

            if progress_callback:
                pct = (idx + 1) / max(total, 1)
                progress_callback(pct, f"Generated voice for dialogue {idx + 1}/{total} ({duration:.1f}s)...")

            # Small polite pause
            if idx < total - 1:
                time.sleep(0.1)

        return updated_segments
