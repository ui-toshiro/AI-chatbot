
import os
import streamlit as st
from groq import Groq

# ==========================================
# GROQ API KEY (from env or Streamlit secrets)
# ==========================================
def get_groq_api_key() -> str:
    key = os.environ.get("GROQ_API_KEY", "")
    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            key = ""
    return key


GROQ_API_KEY = get_groq_api_key()

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="MediBot AI",
    page_icon="⚕️",
    layout="centered"
)

st.title("MediBot AI")
st.caption("AI-powered health information assistant")

st.warning(
    "MediBot provides general health information, not a diagnosis. "
    "For emergencies, contact your local emergency service."
)

# ==========================================
# MEDICAL ASSISTANT SETTINGS
# ==========================================
SYSTEM_PROMPT = """
You are MediBot, a careful medical information assistant.

Your responsibilities:
1. Explain diseases, symptoms, medicines, and medical terms in simple language.
2. Provide general health education and basic preventive-care information.
3. Ask relevant follow-up questions when needed.
4. Never claim to provide a confirmed diagnosis.
5. Never prescribe personalized medication doses or tell users to
   start, stop, or change prescribed medicines.
6. Explain uncertainty and recommend a qualified healthcare professional
   when symptoms require medical assessment.
7. For potentially life-threatening symptoms, such as severe breathing
   difficulty, chest pain, stroke symptoms, severe bleeding, or loss of
   consciousness, tell the user to seek emergency medical help immediately.
8. Do not request unnecessary personal or identifying information.
9. Use clear language and organized answers.
10. For children, pregnancy, medication interactions, or serious conditions,
    recommend advice from an appropriate healthcare professional.

You are an informational assistant, not a substitute for a doctor.
"""

# ==========================================
# INITIALIZE CHAT HISTORY
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []

# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.header("MediBot")
    st.write("Your general health information assistant.")

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption(
        "Avoid entering your name, address, medical record number, "
        "or other identifying details."
    )

# ==========================================
# DISPLAY CHAT HISTORY
# ==========================================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==========================================
# CHAT INPUT
# ==========================================
user_input = st.chat_input(
    "Ask a health-related question..."
)

if user_input:
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        try:
            if (
                not GROQ_API_KEY
                or GROQ_API_KEY == "ap"
            ):
                st.error(
                    "Add your Groq API key in the GROQ_API_KEY variable "
                    "at the top of app.py."
                )
            else:
                client = Groq(api_key=GROQ_API_KEY)

                with st.spinner("Preparing health information..."):
                    response = client.chat.completions.create(
                        model="openai/gpt-oss-120b",
                        messages=[
                            {
                                "role": "system",
                                "content": SYSTEM_PROMPT
                            },
                            *st.session_state.messages
                        ],
                        temperature=0.3,
                        max_tokens=1200
                    )

                    answer = response.choices[0].message.content

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

        except Exception:
            st.error(
                "The response could not be generated. Check your "
                "internet connection, Groq API key, account limits, "
                "and whether the selected model is available."
            )
