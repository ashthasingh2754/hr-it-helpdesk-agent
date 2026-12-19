

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT_STR = str(PROJECT_ROOT)

if PROJECT_ROOT_STR in sys.path:
    sys.path.remove(PROJECT_ROOT_STR)

sys.path.insert(0, PROJECT_ROOT_STR)

import requests
import streamlit as st
from app.voice.voice_service import process_voice_request

API_URL = "http://127.0.0.1:8000"


st.set_page_config(
    page_title="HR-IT Helpdesk Agent",
    page_icon="💼",
    layout="centered",
)

st.title("💼 HR-IT Helpdesk Agent")
st.caption("Your AI-powered HR and IT support assistant")

st.info(
    "Ask questions about company policies, IT support, "
    "or your personal employee information."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            with st.expander("View sources"):
                for source in message["sources"]:
                    st.write(f"📄 {source}")

if prompt := st.chat_input("Ask an HR or IT question..."):
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={"message": prompt},
                    timeout=180,
                )
                response.raise_for_status()
                result = response.json()

                answer = result["answer"]
                st.markdown(answer)

                if result.get("sources"):
                    with st.expander("View sources"):
                        for source in result["sources"]:
                            st.write(f"📄 {source}")

                st.caption(
                    f"Processed using: {result['tool_used']}"
                )

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "sources": result.get("sources", []),
                    }
                )

            except requests.exceptions.RequestException:
                error_message = (
                    "Unable to connect to the helpdesk server. "
                    "Please ensure the FastAPI backend is running."
                )
                st.error(error_message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error_message,
                    }
                )

if st.button("Clear conversation"):
    st.session_state.messages = []
    st.rerun()


st.divider()

st.subheader("🎤 Voice Assistant")
st.caption("Ask your HR or IT question using your voice.")

audio_file = st.file_uploader(
    "Upload a voice recording",
    type=["wav", "mp3", "m4a", "ogg", "webm"],
    key="voice_upload",
)

if audio_file is not None:
    if st.button("Process Voice Question"):
        from pathlib import Path
        import tempfile

        with st.spinner("Listening and processing your question..."):
            try:
                suffix = Path(audio_file.name).suffix or ".wav"

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=suffix,
                ) as temporary_file:
                    temporary_file.write(audio_file.getvalue())
                    audio_path = temporary_file.name

                try:
                    result = process_voice_request(audio_path)
                finally:
                    Path(audio_path).unlink(missing_ok=True)

                if result["success"]:
                    st.success("Voice question processed!")

                    st.markdown("**You asked:**")
                    st.write(result["transcript"])

                    st.markdown("**Assistant's answer:**")
                    st.write(result["answer"])

                    if result["sources"]:
                        with st.expander("View sources"):
                            for source in result["sources"]:
                                st.write(f"📄 {source}")

                    if result.get("speech_generated") and result.get("audio_path"):
                        with open(result["audio_path"], "rb") as audio:
                            st.audio(audio.read(), format="audio/wav")
                    else:
                        st.warning("The text answer is ready, but speech generation failed.")

                else:
                    st.error(result["answer"])

            except Exception:
                st.error(
                    "Unable to process the recording. "
                    "Please try another audio file."
                )
