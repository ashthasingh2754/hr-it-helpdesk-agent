
from app.voice import voice_service


def test_voice_request_success(monkeypatch):
    """Verify successful speech-to-text, agent processing and TTS."""

    monkeypatch.setattr(
        voice_service,
        "transcribe_audio",
        lambda path: {
            "success": True,
            "text": "How many sick leave days are provided?",
            "language": "en",
            "message": "Audio transcribed successfully.",
        },
    )

    monkeypatch.setattr(
        voice_service,
        "run_helpdesk_agent",
        lambda question: {
            "question": question,
            "answer": "Employees receive 10 sick leave days.",
            "sources": ["leave_and_attendance.md"],
            "tool_used": "RAG",
            "allowed": True,
        },
    )

    monkeypatch.setattr(
        voice_service,
        "generate_speech",
        lambda text, filename: {
            "success": True,
            "audio_path": "audio_cache/voice_response.wav",
            "message": "Speech generated successfully.",
        },
    )

    result = voice_service.process_voice_request("sample.wav")

    assert result["success"] is True
    assert "10 sick leave days" in result["answer"]
    assert result["transcript"] == (
        "How many sick leave days are provided?"
    )
    assert result["sources"] == ["leave_and_attendance.md"]
    assert result["speech_generated"] is True


def test_voice_transcription_failure(monkeypatch):
    """Verify that failed transcription stops further processing."""

    monkeypatch.setattr(
        voice_service,
        "transcribe_audio",
        lambda path: {
            "success": False,
            "text": "",
            "language": None,
            "message": "Unable to transcribe the audio.",
        },
    )

    result = voice_service.process_voice_request("invalid.wav")

    assert result["success"] is False
    assert result["transcript"] == ""
    assert result["audio_path"] is None
    assert result["sources"] == []
