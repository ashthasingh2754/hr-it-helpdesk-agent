
from faster_whisper import WhisperModel

# Load the model once and reuse it.
# CPU + INT8 keeps memory usage manageable.
MODEL_SIZE = "base"
DEVICE = "cpu"
COMPUTE_TYPE = "int8"

_whisper_model = None


def get_whisper_model():
    global _whisper_model

    if _whisper_model is None:
        print("Loading speech recognition model...")
        _whisper_model = WhisperModel(
            MODEL_SIZE,
            device=DEVICE,
            compute_type=COMPUTE_TYPE,
        )
        print("Speech recognition model loaded.")

    return _whisper_model


def transcribe_audio(audio_path: str) -> dict:
    """
    Convert an audio file into text using Faster-Whisper.
    """

    try:
        model = get_whisper_model()

        segments, info = model.transcribe(
            audio_path,
            beam_size=5,
            vad_filter=True,
        )

        transcript = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        if not transcript:
            return {
                "success": False,
                "text": "",
                "language": info.language,
                "message": "No speech could be detected in the audio.",
            }

        return {
            "success": True,
            "text": transcript,
            "language": info.language,
            "message": "Audio transcribed successfully.",
        }

    except Exception as error:
        print(
            f"TRANSCRIPTION ERROR: "
            f"{type(error).__name__}: {error}"
        )
        return {
            "success": False,
            "text": "",
            "language": None,
            "message": "Unable to transcribe the audio. Please try again.",
    }
