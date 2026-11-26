"""
Video Processor Module - Dubify AI
==================================
Handles video validation, metadata extraction via FFprobe,
and audio extraction to 16 kHz mono PCM WAV format for Whisper.
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional, Tuple


def get_ffmpeg_paths() -> Tuple[str, str]:
    """Find the best available ffmpeg and ffprobe binaries."""
    # Check candidate locations for workspace/local tools first
    candidates = [
        Path.cwd() / ".tools" / "bin",
        Path(__file__).resolve().parent.parent / ".tools" / "bin",
        Path(__file__).resolve().parent.parent.parent / ".tools" / "bin",
        Path(__file__).resolve().parent / ".tools" / "bin",
    ]

    local_ffmpeg = None
    local_ffprobe = None

    for c in candidates:
        ff = c / "ffmpeg"
        fp = c / "ffprobe"
        if not local_ffmpeg and ff.is_file() and os.access(ff, os.X_OK):
            local_ffmpeg = str(ff)
        if not local_ffprobe and fp.is_file() and os.access(fp, os.X_OK):
            local_ffprobe = str(fp)
        if local_ffmpeg and local_ffprobe:
            break

    ffmpeg_bin = local_ffmpeg or shutil.which("ffmpeg")
    ffprobe_bin = local_ffprobe or shutil.which("ffprobe")

    if not ffmpeg_bin:
        raise FileNotFoundError(
            "FFmpeg binary not found! Please install FFmpeg or place the binary in .tools/bin/ffmpeg."
        )
    if not ffprobe_bin:
        raise FileNotFoundError(
            "FFprobe binary not found! Please install FFprobe or place the binary in .tools/bin/ffprobe."
        )

    # Ensure ffmpeg folder is in system PATH
    ffmpeg_dir = str(Path(ffmpeg_bin).parent)
    if ffmpeg_dir not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{ffmpeg_dir}:{os.environ.get('PATH', '')}"

    return ffmpeg_bin, ffprobe_bin


class VideoProcessor:
    """Provides video validation, metadata inspection, and audio extraction."""

    SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".webm"}
    MAX_FILE_SIZE_MB = 1024  # 1GB demo limit

    def __init__(self):
        self.ffmpeg_path, self.ffprobe_path = get_ffmpeg_paths()

    def validate_video_file(self, file_path: str) -> Tuple[bool, str]:
        """
        Validate that the file exists, has a supported extension, and has valid size.
        Returns: (is_valid, error_or_success_message)
        """
        path = Path(file_path)
        if not path.is_file():
            return False, f"File does not exist: {file_path}"

        suffix = path.suffix.lower()
        if suffix not in self.SUPPORTED_EXTENSIONS:
            return False, f"Unsupported file extension '{suffix}'. Supported: {', '.join(sorted(self.SUPPORTED_EXTENSIONS))}"

        size_bytes = path.stat().st_size
        if size_bytes == 0:
            return False, "Uploaded video file is empty (0 bytes)."

        size_mb = size_bytes / (1024 * 1024)
        if size_mb > self.MAX_FILE_SIZE_MB:
            return False, f"File size ({size_mb:.1f} MB) exceeds maximum allowed limit of {self.MAX_FILE_SIZE_MB} MB."

        return True, "File is valid."

    def get_metadata(self, file_path: str) -> Dict[str, Any]:
        """
        Use FFprobe to extract detailed technical video and audio metadata.
        """
        cmd = [
            self.ffprobe_path,
            "-v", "error",
            "-show_entries", "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,channels,sample_rate",
            "-of", "json",
            file_path
        ]

        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            probe_data = json.loads(res.stdout)
        except Exception as e:
            raise RuntimeError(f"FFprobe metadata extraction failed: {e}")

        streams = probe_data.get("streams", [])
        fmt = probe_data.get("format", {})

        video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
        audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

        duration = float(fmt.get("duration", 0.0))
        if duration == 0.0 and video_stream:
            duration = float(video_stream.get("duration", 0.0))

        width = video_stream.get("width") if video_stream else None
        height = video_stream.get("height") if video_stream else None
        resolution = f"{width}x{height}" if width and height else "Unknown"

        # Frame rate calculation
        fps_str = video_stream.get("r_frame_rate", "0/1") if video_stream else "0/1"
        try:
            num, den = map(int, fps_str.split("/"))
            fps = round(num / den, 2) if den != 0 else 0.0
        except Exception:
            fps = 0.0

        file_size_bytes = int(fmt.get("size", os.path.getsize(file_path)))
        file_size_mb = round(file_size_bytes / (1024 * 1024), 2)

        return {
            "file_path": file_path,
            "filename": Path(file_path).name,
            "duration": round(duration, 2),
            "duration_formatted": self.format_duration(duration),
            "file_size_mb": file_size_mb,
            "file_size_bytes": file_size_bytes,
            "resolution": resolution,
            "width": width,
            "height": height,
            "fps": fps,
            "video_codec": video_stream.get("codec_name") if video_stream else None,
            "has_audio": audio_stream is not None,
            "audio_codec": audio_stream.get("codec_name") if audio_stream else None,
            "audio_channels": audio_stream.get("channels") if audio_stream else 0,
            "audio_sample_rate": audio_stream.get("sample_rate") if audio_stream else None,
        }

    def extract_audio(self, video_path: str, output_wav_path: str) -> str:
        """
        Extract the audio stream from the video and convert to 16 kHz mono PCM WAV format.
        This format is optimal for Faster-Whisper and downstream speech analysis.
        """
        valid, msg = self.validate_video_file(video_path)
        if not valid:
            raise ValueError(msg)

        meta = self.get_metadata(video_path)
        if not meta["has_audio"]:
            raise ValueError(f"The video '{Path(video_path).name}' contains no audio track to transcribe or dub.")

        out_path = Path(output_wav_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        cmd = [
            self.ffmpeg_path,
            "-y",                     # Overwrite output
            "-i", video_path,         # Input video
            "-vn",                    # Discard video
            "-acodec", "pcm_s16le",   # 16-bit PCM WAV
            "-ar", "16000",           # 16 kHz sample rate
            "-ac", "1",               # Mono channel
            str(out_path)
        ]

        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"FFmpeg audio extraction failed: {e.stderr}")

        if not out_path.exists() or out_path.stat().st_size == 0:
            raise RuntimeError(f"FFmpeg produced an empty or missing audio file: {output_wav_path}")

        return str(out_path.resolve())

    @staticmethod
    def format_duration(seconds: float) -> str:
        """Format seconds into HH:MM:SS or MM:SS."""
        s = int(round(seconds))
        hours = s // 3600
        minutes = (s % 3600) // 60
        secs = s % 60
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"
        return f"{minutes:02d}:{secs:02d}"
