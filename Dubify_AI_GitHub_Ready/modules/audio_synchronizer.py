"""
Audio Synchronization Module - Dubify AI
========================================
Synchronizes generated dialogue audio with original video timestamps,
prevents dialogue overlap, fills gaps with silence, and outputs a single
master dubbed audio track matching the total video duration.
"""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable
from pydub import AudioSegment


class AudioSynchronizer:
    """Combines individual dialogue audio segments into a synchronized audio track."""

    def __init__(self):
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

    def synchronize(
        self,
        segments: List[Dict[str, Any]],
        total_duration_sec: float,
        output_audio_path: str,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> str:
        """
        Build a continuous audio track:
        1. Initialize track with total video duration of silence.
        2. Place each dialogue segment at its target timestamp.
        3. If a segment would collide with the next segment's start, adjust placement or trim safely.
        """
        total_duration_ms = int(max(total_duration_sec, 1.0) * 1000)

        if progress_callback:
            progress_callback(0.1, "Initializing silence track for video duration...")

        # Create base silent audio track matching video duration
        master_track = AudioSegment.silent(duration=total_duration_ms)

        total_segments = len(segments)
        last_end_ms = 0

        for idx, seg in enumerate(segments):
            audio_path = seg.get("audio_path")
            if not audio_path or not os.path.exists(audio_path):
                continue

            # Load segment audio
            clip = AudioSegment.from_file(audio_path)
            clip_len_ms = len(clip)

            # Start timestamp in ms
            target_start_ms = int(seg.get("start", 0.0) * 1000)

            # Prevent overlap with previous dialogue
            actual_start_ms = max(target_start_ms, last_end_ms)

            # Check if next segment exists and avoid stomping it
            if idx + 1 < total_segments:
                next_start_ms = int(segments[idx + 1].get("start", 0.0) * 1000)
                available_window_ms = next_start_ms - actual_start_ms
                if available_window_ms > 200 and clip_len_ms > available_window_ms:
                    # If clip is only slightly longer than the gap, speed it up or gently truncate
                    # speedup factor up to 1.3x
                    speed_factor = min(1.3, clip_len_ms / available_window_ms)
                    if speed_factor > 1.05:
                        try:
                            # Apply pydub speedup
                            from pydub.effects import speedup
                            clip = speedup(clip, playback_speed=speed_factor)
                            clip_len_ms = len(clip)
                        except Exception:
                            pass

            # Overlay clip onto master track at actual_start_ms
            if actual_start_ms < len(master_track):
                master_track = master_track.overlay(clip, position=actual_start_ms)
                last_end_ms = actual_start_ms + clip_len_ms

            if progress_callback:
                pct = 0.1 + 0.8 * ((idx + 1) / max(total_segments, 1))
                progress_callback(pct, f"Synchronized dialogue {idx + 1}/{total_segments} at {actual_start_ms/1000:.1f}s...")

        # Ensure master track matches exact target duration
        if len(master_track) > total_duration_ms:
            master_track = master_track[:total_duration_ms]
        elif len(master_track) < total_duration_ms:
            padding = AudioSegment.silent(duration=total_duration_ms - len(master_track))
            master_track = master_track + padding

        # Export final synchronized audio
        out_path = Path(output_audio_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        master_track.export(str(out_path), format="wav")

        if progress_callback:
            progress_callback(1.0, f"Master synchronized audio exported ({total_duration_sec:.1f}s).")

        return str(out_path.resolve())
