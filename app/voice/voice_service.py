
from app.voice.speech_to_text import transcribe_audio
from app.voice.text_to_speech import generate_speech
from app.agent.graph import run_helpdesk_agent


def process_voice_request(audio_path: str) -> dict:
    """
    Process an employee's voice question:
    1. Convert audio to text.
    2. Send text through the existing HR-IT agent.
    3. Generate spoken audio from the answer.
    """

    # Step 1: Speech-to-text
    transcription = transcribe_audio(audio_path)

    if not transcription["success"]:
        return {
            "success": False,
            "transcript": "",
            "answer": transcription["message"],
            "audio_path": None,
            "sources": [],
        }

    transcript = transcription["text"]

    # Step 2: Run the existing agent and all its guardrails.
    agent_result = run_helpdesk_agent(transcript)

    answer = agent_result["answer"]

    # Step 3: Generate spoken response.
    speech_result = generate_speech(answer, "voice_response.wav")

    return {
        "success": True,
        "transcript": agent_result["question"],
        "answer": answer,
        "audio_path": speech_result["audio_path"],
        "sources": agent_result["sources"],
        "tool_used": agent_result["tool_used"],
        "speech_generated": speech_result["success"],
    }
