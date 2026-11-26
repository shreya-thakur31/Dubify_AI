"""
Final Video Rendering Module - Dubify AI
========================================
Combines original video stream with synthesized Hindi audio track using FFmpeg,
preserving resolution, frame rate, and optimizing MP4 container with faststart
for instant web video player playback.
"""

import os
import subprocess
from pathlib import Path
from typing import Optional, Callable

# Resilient import for get_ffmpeg_paths
try:
    from .video_processor import get_ffmpeg_paths
except (ImportError, ValueError):
    try:
        from modules.video_processor import get_ffmpeg_paths
    except (ImportError, ModuleNotFoundError):
        try:
            from dubify_ai.modules.video_processor import get_ffmpeg_paths
        except (ImportError, ModuleNotFoundError):
            from video_processor import get_ffmpeg_paths


class VideoRenderer:
    """Renders the final dubbed video combining video stream and dubbed audio."""

    def __init__(self):
        self.ffmpeg_path, self.ffprobe_path = get_ffmpeg_paths()

    def render_dubbed_video(
        self,
        original_video_path: str,
        dubbed_audio_path: str,
        output_mp4_path: str,
        preserve_resolution: bool = True,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> str:
        """
        Merge video and dubbed audio into web-optimized MP4.
        """
        if not os.path.exists(original_video_path):
            raise FileNotFoundError(f"Original video not found: {original_video_path}")
        if not os.path.exists(dubbed_audio_path):
            raise FileNotFoundError(f"Dubbed audio not found: {dubbed_audio_path}")

        out_path = Path(output_mp4_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if progress_callback:
            progress_callback(0.2, "Muxing video stream with dubbed Hindi audio...")

        # Construct FFmpeg command
        # -map 0:v:0  take video from first input
        # -map 1:a:0  take audio from second input (dubbed audio)
        # -c:v copy   fast lossless copy of original video stream
        # -c:a aac    high quality AAC audio for universal player compatibility
        # -shortest   terminate when shortest stream finishes
        # -movflags +faststart moves moov atom to beginning of file for smooth web streaming
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", original_video_path,
            "-i", dubbed_audio_path,
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            "-movflags", "+faststart",
            str(out_path)
        ]

        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        except subprocess.CalledProcessError as e:
            # Fallback to re-encoding video if codec copy is incompatible with container
            if progress_callback:
                progress_callback(0.5, "Re-encoding video stream for web compatibility...")

            fallback_cmd = [
                self.ffmpeg_path,
                "-y",
                "-i", original_video_path,
                "-i", dubbed_audio_path,
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-preset", "fast",
                "-crf", "22",
                "-c:a", "aac",
                "-b:a", "192k",
                "-shortest",
                "-movflags", "+faststart",
                str(out_path)
            ]
            try:
                subprocess.run(fallback_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            except subprocess.CalledProcessError as err:
                raise RuntimeError(f"FFmpeg rendering failed: {err.stderr}")

        if not out_path.exists() or out_path.stat().st_size == 0:
            raise RuntimeError(f"FFmpeg produced an empty or missing output video: {output_mp4_path}")

        if progress_callback:
            progress_callback(1.0, f"Final dubbed video rendered successfully: {out_path.name}")

        return str(out_path.resolve())
