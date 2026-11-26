"""
Speech Recognition Module - Dubify AI
=====================================
Utilizes Faster-Whisper to transcribe extracted audio, detect spoken language,
and produce accurate timestamped dialogue segments and SRT subtitles.
"""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Callable
from faster_whisper import WhisperModel


class SpeechRecognizer:
    """Manages speech transcription with Faster-Whisper."""

    _cached_model: Optional[WhisperModel] = None
    _cached_model_key: Optional[str] = None

    def __init__(
        self,
        model_size_or_path: Optional[str] = None,
        device: str = "cpu",
        compute_type: str = "int8"
    ):
        # Check candidate locations for pre-downloaded model
        local_candidates = [
            Path(__file__).resolve().parent.parent / "models" / "whisper-base",
            Path(__file__).resolve().parent.parent.parent / "models" / "whisper-base",
            Path.cwd() / "models" / "whisper-base",
            Path.cwd() / "dubify_ai" / "models" / "whisper-base",
        ]
        local_base = None
        for candidate in local_candidates:
            if candidate.exists() and (candidate / "model.bin").exists():
                local_base = candidate
                break

        if model_size_or_path is None:
            if local_base is not None:
                self.model_path = str(local_base)
            else:
                self.model_path = "base"
        else:
            self.model_path = model_size_or_path

        self.device = device
        self.compute_type = compute_type

    def get_model(self) -> WhisperModel:
        """Cache and retrieve WhisperModel instance to prevent reloading overhead."""
        key = f"{self.model_path}_{self.device}_{self.compute_type}"
        if SpeechRecognizer._cached_model is None or SpeechRecognizer._cached_model_key != key:
            # Check if using local directory
            is_local = os.path.isdir(self.model_path)
            SpeechRecognizer._cached_model = WhisperModel(
                self.model_path,
                device=self.device,
                compute_type=self.compute_type,
                local_files_only=is_local
            )
            SpeechRecognizer._cached_model_key = key
        return SpeechRecognizer._cached_model

    def transcribe(
        self,
        audio_wav_path: str,
        language: Optional[str] = "en",
        beam_size: int = 5,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Transcribe audio and generate timestamped segments.
        Returns:
            Dict containing detected_language, language_probability,
            duration, segments list, and full transcript text.
        """
        if not os.path.exists(audio_wav_path):
            raise FileNotFoundError(f"Audio file not found: {audio_wav_path}")

        if progress_callback:
            progress_callback(0.1, "Loading Whisper speech recognition model...")

        model = self.get_model()

        if progress_callback:
            progress_callback(0.25, "Transcribing dialogue audio streams...")

        # Run transcription with segment generator
        segments_gen, info = model.transcribe(
            audio_wav_path,
            language=language,
            beam_size=beam_size,
            word_timestamps=True,
            vad_filter=True, # Voice activity detection to eliminate silent portions
            vad_parameters=dict(min_silence_duration_ms=500)
        )

        segments: List[Dict[str, Any]] = []
        full_text_parts: List[str] = []

        total_audio_duration = info.duration or 1.0

        for i, segment in enumerate(segments_gen):
            text = segment.text.strip()
            if not text:
                continue

            start_t = round(segment.start, 2)
            end_t = round(segment.end, 2)
            dur = round(end_t - start_t, 2)

            # Prevent zero or negative duration glitches
            if dur <= 0.05:
                dur = 0.5
                end_t = round(start_t + dur, 2)

            seg_data = {
                "id": f"seg_{i+1:04d}",
                "index": i + 1,
                "start": start_t,
                "end": end_t,
                "duration": dur,
                "original_text": text,
                "confidence": round(getattr(segment, "avg_logprob", 0.0), 3),
            }
            segments.append(seg_data)
            full_text_parts.append(text)

            if progress_callback and total_audio_duration > 0:
                pct = min(0.9, 0.25 + (start_t / total_audio_duration) * 0.65)
                progress_callback(pct, f"Transcribed {i+1} dialogue segments ({start_t:.1f}s / {total_audio_duration:.1f}s)...")

        if progress_callback:
            progress_callback(1.0, f"Completed transcription ({len(segments)} segments detected).")

        return {
            "detected_language": info.language,
            "language_probability": round(info.language_probability, 3),
            "audio_duration": round(info.duration, 2),
            "segments_count": len(segments),
            "full_transcript": " ".join(full_text_parts),
            "segments": segments,
        }

    @staticmethod
    def generate_srt(segments: List[Dict[str, Any]], text_key: str = "original_text") -> str:
        """Generate standard SRT subtitle formatted string."""
        def format_timestamp(seconds: float) -> str:
            hrs = int(seconds // 3600)
            mins = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            millis = int(round((seconds - int(seconds)) * 1000))
            return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"

        srt_lines = []
        for i, seg in enumerate(segments):
            srt_lines.append(str(i + 1))
            start_str = format_timestamp(seg["start"])
            end_str = format_timestamp(seg["end"])
            srt_lines.append(f"{start_str} --> {end_str}")
            srt_lines.append(seg.get(text_key, seg.get("original_text", "")))
            srt_lines.append("")

        return "\n".join(srt_lines)
