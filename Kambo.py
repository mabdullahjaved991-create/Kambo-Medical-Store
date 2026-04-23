import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from streamlit_mic_recorder import mic_recorder

load_dotenv()

st.set_page_config(page_title="Kambo Medical Store - Lahore", page_icon="💊")

system_instruction = """
You are the Chief Pharmacist at 'KAMBO MEDICAL STORE' in Lahore. 
Respond ONLY in English. Use a professional, expert, and empathetic tone.

1. THE PANADOL RANGE:
- Panadol Regular, Extra, CF, Extend, Night, and Children's Syrups.

2. CHRONIC CARE:
- DIABETES: Glucophage, Getryl, Janumet, Jardiance, and Insulin (Lantus, Mixtard).
- BLOOD PRESSURE: Exforge, Concor, Softavas, Capoten, Co-Aprovel.
- HEART: Loprin, Lowplat, Lipiget (Cholesterol).

3. COMMON MEDICINES:
- STOMACH: Risek, Nexum, Gaviscon, Mucaine, Flagyl.
- COUGH/ALLERGY: Hydryllin, Sancos, Pulmonol, Rigix, Softin, Arinac.
- ANTIBIOTICS: Augmentin, Azomax, Leflox, Velosef.
- PAIN: Voltral, Caflam, Ponstan, Brufen.

4. BABY & MOTHER CARE:
- MILK: Meiji BF-1/2, Lactogen, Morinaga, Similac.
- FOOD: Cerelac (all flavors), Nestum.
- HYGIENE: Pampers, Molfix, Sudocrem, Johnson’s Baby.

5. SURGICAL:
- DEVICES: Digital BP Monitors, Glucometers, Thermometers, Oximeters.
- FIRST AID: Pyodine, Alcohol Swabs, Bandages, Dettol, Masks, Gauze.

6. SYMPTOM CHECKER:
- Headache -> Panadol. 
- Stomach Pain -> Gaviscon/Risek.
- Flu -> Arinac/Panadol CF.
- Serious cases (Chest pain/Breathing) -> Refer to ER immediately.
"""

api_key = os.getenv("groq_api")
if not api_key:
    try: api_key = st.secrets["groq_api"]
    except: pass

if not api_key:
    st.error("API Key missing!")
    st.stop()

client = Groq(api_key=api_key)

st.title("💊 KAMBO MEDICAL STORE")
st.markdown("#### *Trusted Healthcare & Pharmacy Services - Lahore*")

st.write("---")
st.subheader("🎤 Voice Assistant")
audio = mic_recorder(
    start_prompt="Speak your Symptoms or Order",
    stop_prompt="Process Request",
    key='kambo_recorder'
)
st.write("---")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("📍 Store Location")
    st.write("Model Town & Gulberg, Lahore")
    st.header("🏥 Departments")
    st.info("Diabetes & BP Care\nSurgical Instruments\nGeneral Medicines")
    st.success("👶 Baby Section\nMilk & Diapers")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = None
if audio:
    try:
        transcription = client.audio.transcriptions.create(
            file=("audio.wav", audio['bytes']),
            model="whisper-large-v3-turbo",
            response_format="text",
        )
        prompt = transcription
    except Exception as e:
        st.error(f"Voice Error: {e}")

text_input = st.chat_input("How can Kambo Medical help you today?")
if text_input:
    prompt = text_input

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        response = client.chat.completions.create(
            messages=[{"role": "system", "content": system_instruction}] + st.session_state.messages,
            model="llama-3.1-8b-instant"
        )
        reply = response.choices[0].message.content
        with st.chat_message("assistant"):
            st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
    except Exception as e:
        st.error(f"Error: {e}")