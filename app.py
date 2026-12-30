import streamlit as st

APP_NAME = "Saathi AI"          # change your project name here
MODELS = ["gemini-flash-latest", "gemini-3.5-flash-lite"]  # second is the backup
MODES = {
    "Chat": "You are a friendly, helpful assistant. Answer clearly and briefly.",
    "Study": "You are a patient tutor. Explain step by step with a simple example.",
    "Code": "You are a coding mentor. Give working code and a short explanation.",
    "Writing": "You are a writing coach. Draft and improve text in a natural voice.",
}
IDEAS = {
    "Chat": ["Plan my day", "Give me 3 project ideas", "Suggest a healthy habit"],
    "Study": ["Explain recursion", "What is photosynthesis?", "Quiz me on SQL"],
    "Code": ["Python calculator", "Explain a REST API", "Centre a div in CSS"],
    "Writing": ["Write a leave email", "Improve my introduction", "LinkedIn post idea"],
}

st.set_page_config(page_title=APP_NAME, page_icon="✨", layout="centered")

st.markdown("""<style>
.stApp {background: radial-gradient(circle at 15% 0%, #2b2466 0, transparent 45%),
        radial-gradient(circle at 100% 20%, #0d4a55 0, transparent 40%), #100e24;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 760px; padding-top: 3.5rem;}
.hero {text-align: center; margin-bottom: 1.2rem;}
.hero h1 {font-size: clamp(2.2rem, 9vw, 3.8rem); margin: 0; padding: 0;
          background: linear-gradient(90deg, #b9a8ff, #5eead4);
          -webkit-background-clip: text; color: transparent;}
.hero p {color: #c9c6e8; margin-top: .4rem;}
.stButton button, .stDownloadButton button {width: 100%; border-radius: 14px; min-height: 3rem;}
.stButton button:hover {border-color: #5eead4; color: #5eead4;}
[data-testid="stChatMessage"] {background: rgba(255,255,255,.06); border-radius: 18px; padding: 1rem;}
@media (max-width: 640px) {.block-container {padding-left: .8rem; padding-right: .8rem;}}
</style>""", unsafe_allow_html=True)

st.session_state.setdefault("messages", [])


def get_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:  # no secrets.toml file yet
        return ""


def reply(history, mode, key, pdf=None):
    """Yield the answer piece by piece. Without a key, show a demo answer."""
    if not key:
        yield ("**Demo mode.** The app works, but no API key is set yet. "
               "Add `GEMINI_API_KEY` in `.streamlit/secrets.toml` for real answers.")
        return
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=key)
    contents = [
        types.Content(role="user" if m["role"] == "user" else "model",
                      parts=[types.Part(text=m["content"])])
        for m in history[-20:]
    ]
    if pdf:  # send the PDF along with the first message
        contents[0].parts.insert(0, types.Part.from_bytes(data=pdf, mime_type="application/pdf"))
    config = types.GenerateContentConfig(system_instruction=MODES[mode])
    error = None
    for model in MODELS:
        sent = False
        try:
            for chunk in client.models.generate_content_stream(
                    model=model, contents=contents, config=config):
                if chunk.text:
                    sent = True
                    yield chunk.text
            return
        except Exception as e:
            error = e
            if sent:
                break
    yield f"\n\nCould not get an answer. Check your key or wait a minute.\n\n`{str(error)[:250]}`"


with st.sidebar:
    st.header("Settings")
    mode = st.radio("Mode", list(MODES))
    key = get_key() or st.text_input("Gemini API key (optional)", type="password")
    if st.button("New chat"):
        st.session_state.messages = []
        st.rerun()
    if st.session_state.messages:
        chat = "\n\n".join(f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages)
        st.download_button("Download chat", chat, "chat.txt")

st.markdown(f'<div class="hero"><h1>{APP_NAME}</h1>'
            '<p>Your companion for study, code and writing</p></div>', unsafe_allow_html=True)

doc = st.file_uploader("📄 Upload a PDF and ask questions about it (max 10 MB)", type="pdf")
pdf = None
if doc and doc.size > 10 * 1024 * 1024:
    st.error("This PDF is over 10 MB. Please upload a smaller one.")
elif doc:
    pdf = doc.getvalue()
    st.success(f"Ready: ask anything about {doc.name}")

picked = None
if not st.session_state.messages:
    for col, idea in zip(st.columns(3), ["Summarise this PDF", "List the key points", "Make 5 quiz questions"]
                         if pdf else IDEAS[mode]):
        if col.button(idea):
            picked = idea

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

prompt = st.chat_input("Ask anything...") or picked
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        answer = st.write_stream(reply(st.session_state.messages, mode, key, pdf))
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
