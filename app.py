import os
import streamlit as st
from groq import Groq

# ==============================
# GROQ API KEY (from env or Streamlit secrets)
# ==============================
def get_groq_api_key() -> str:
    key = os.environ.get("GROQ_API_KEY", "")
    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            key = ""
    return key


GROQ_API_KEY = get_groq_api_key()

# ==============================
# PAGE CONFIG
# ==============================
st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

st.title("AI Chatbot")
st.caption("Powered by Groq")

# ==============================
# CHAT HISTORY
# ==============================
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==============================
# CHAT INPUT
# ==============================
user_input = st.chat_input("Type your message...")

if user_input:

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # Generate response
    with st.chat_message("assistant"):
        if not GROQ_API_KEY:
            st.error("Missing GROQ_API_KEY. Set it as an environment variable or in Streamlit secrets.")
        else:
            with st.spinner("Thinking..."):

                try:
                    client = Groq(api_key=GROQ_API_KEY)
                    response = client.chat.completions.create(
                        model="openai/gpt-oss-120b",
                        messages=[
                            {
                                "role": "system",
                                "content": "You are a helpful AI assistant."
                            },
                            *st.session_state.messages
                        ],
                        temperature=0.7,
                        max_tokens=1024
                    )

                    answer = response.choices[0].message.content
                    st.markdown(answer)

                    # Save assistant response
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:
                    st.error(f"Error: {e}")