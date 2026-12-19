
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
VOICE_DIRECTORY = PROJECT_ROOT / "voice_models"
OUTPUT_DIRECTORY = PROJECT_ROOT / "audio_cache"

MODEL_PATH = VOICE_DIRECTORY / "en_US-lessac-medium.onnx"
CONFIG_PATH = VOICE_DIRECTORY / "en_US-lessac-medium.onnx.json"


def generate_speech(text: str, output_filename: str = "response.wav") -> dict:
    """Convert text into speech using the local Piper voice model."""

    if not text or not text.strip():
        return {
            "success": False,
            "audio_path": None,
            "message": "No text provided for speech generation.",
        }

    if not MODEL_PATH.exists() or not CONFIG_PATH.exists():
        return {
            "success": False,
            "audio_path": None,
            "message": "Piper voice model is not installed yet.",
        }

    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIRECTORY / output_filename

    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "piper",
                "-m",
                str(MODEL_PATH),
                "-c",
                str(CONFIG_PATH),
                "-f",
                str(output_path),
            ],
            input=text,
            text=True,
            capture_output=True,
            check=True,
            timeout=120,
        )

        return {
            "success": True,
            "audio_path": str(output_path),
            "message": "Speech generated successfully.",
        }

    except (subprocess.SubprocessError, OSError):
        return {
            "success": False,
            "audio_path": None,
            "message": "Unable to generate speech.",
        }
