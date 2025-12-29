import os
import streamlit as st
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model = "gemini-3-flash-preview"

# ---------------- UI CONFIG ----------------
st.set_page_config(page_title="SARVA – Survival AI", layout="centered")

st.title("🛡️ SARVA – AI Disaster Survival Assistant")
st.write("Stay calm. Describe what is happening, and SARVA tells you what to do — fast.")

# ---------------- SIDEBAR SETTINGS ----------------
st.sidebar.header("⚡ Emergency & Settings")

panic_mode = st.sidebar.checkbox("🔴 PANIC MODE (3-step response only)")
auto_lang = st.sidebar.checkbox("🌐 Auto Detect Language", value=True)

st.sidebar.subheader("👨‍👩‍👧 Customize Response")
elderly = st.sidebar.checkbox("Elderly present")
children = st.sidebar.checkbox("Children present")
medical = st.sidebar.checkbox("Medical condition")

# ---------------- MAIN INPUT ----------------
user_input = st.text_area("Describe situation:", placeholder="Example: Water is entering my house and lights are flickering...", height=140)

generate = st.button("🚨 Generate Response")

st.write("---")

# ---------------- PROCESS ----------------
if generate:
    if not user_input.strip():
        st.error("⚠️ Please type what is happening.")
        st.stop()

    # Build profile context
    profile = []
    if elderly: profile.append("elderly present")
    if children: profile.append("children present")
    if medical: profile.append("medical condition present")
    profile_context = ", ".join(profile)

    # Panic response style
    instruction_style = (
        "Use ONLY 3 survival steps. No explanations."
        if panic_mode else
        "Use full structured survival format."
    )

    # Language rule
    lang_instruction = (
        "Detect language from user input and reply in same language."
        if auto_lang else
        "Respond in English."
    )

    # Final prompt
    final_prompt = f"""
{lang_instruction}
User situation: {user_input}
User context: {profile_context}
Instruction rule: {instruction_style}
"""

    # Call Gemini model
    contents = [types.Content(role="user", parts=[types.Part.from_text(text=final_prompt)])]
    cfg = types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level="HIGH"))

    st.subheader("📢 Survival Instructions")
    box = st.empty()
    output = ""

    for chunk in client.models.generate_content_stream(
        model=model,
        contents=contents,
        config=cfg
    ):
        output += chunk.text or ""
        box.markdown(output.replace("\n", "  \n"))
