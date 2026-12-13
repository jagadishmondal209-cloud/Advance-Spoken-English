import streamlit as st
import google.generativeai as genai
from gtts import gTTS
import io
import difflib

# পেজ কনফিগারেশন
st.set_page_config(page_title="AI Spoken English Tutor", page_icon="🗣️", layout="centered")

st.title("🗣️ AI Spoken English Master")
st.caption("আপনার ব্যক্তিগত ইংরেজি শেখার স্মার্ট সহকারী")

# সাইডবারে API Key নেওয়ার ব্যবস্থা
with st.sidebar:
    st.header("⚙️ সেটিংস")
    api_key = st.text_input("আপনার Gemini API Key দিন:", type="password")
    st.info("AI টিউটর ফিচারটি ব্যবহার করতে Google AI Studio থেকে ফ্রি API Key নিয়ে এখানে বসান।")

# টেক্সট থেকে অডিও তৈরির ফাংশন
def text_to_speech(text):
    tts = gTTS(text=text, lang='en')
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    return audio_fp

# ৪টি ফিচারের জন্য ৪টি ট্যাব
tab1, tab2, tab3, tab4 = st.tabs([
    "📚 প্রতিদিনের বাক্য", 
    "🎤 ভয়েস প্র্যাকটিস", 
    "🤖 AI টিউটর চ্যাট", 
    "📝 কুইজ"
])

# --- ট্যাব ১: প্রতিদিনের ইংরেজি বাক্য ---
with tab1:
    st.subheader("প্রতিদিনের ব্যবহৃত ইংরেজি বাক্য ও বাংলা অর্থ")
    sentences = [
        {"en": "How is everything going?", "bn": "সবকিছু কেমন চলছে?"},
        {"en": "Could you please repeat that?", "bn": "আপনি কি দয়া করে ওটা আবার বলবেন?"},
        {"en": "I am looking forward to meeting you.", "bn": "আমি আপনার সাথে দেখা করার অপেক্ষায় আছি।"},
        {"en": "It doesn't matter at all.", "bn": "এতে কিছু যায় আসে না।"},
        {"en": "Let me think about it.", "bn": "আমাকে এটা নিয়ে একটু ভাবতে দিন।"}
    ]
    
    for idx, item in enumerate(sentences):
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**{item['en']}**")
                st.write(f"বাংলা: {item['bn']}")
            with col2:
                if st.button("🔊 শুনুন", key=f"audio_{idx}"):
                    audio_bytes = text_to_speech(item['en'])
                    st.audio(audio_bytes, format="audio/mp3")

# --- ট্যাব ২: ভয়েস প্র্যাকটিস (Speaking) ---
with tab2:
    st.subheader("🎤 কথা বলে উচ্চারণ চেক করুন")
    target_sentence = st.selectbox(
        "প্র্যাকটিস করার জন্য একটি বাক্য বেছে নিন:",
        [
            "Practice makes a man perfect.",
            "Learning English is fun and easy.",
            "Can you help me find the nearest station?"
        ]
    )
    st.info(f"নিচের বাক্যটি স্পষ্টভাবে বলুন: **{target_sentence}**")
    
    # অডিও রেকর্ড ইনপুট (Streamlit বিল্ট-ইন ফিচার)
    audio_value = st.audio_input("মাইক্রোফোন বাটনে ক্লিক করে কথা বলুন")
    
    if audio_value:
        st.audio(audio_value)
        if api_key:
            with st.spinner("আপনার ভয়েস বিশ্লেষণ করা হচ্ছে..."):
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    
                    # অডিও ফাইল থেকে টেক্সট ও ফিডব্যাক নেওয়া
                    audio_bytes = audio_value.read()
                    response = model.generate_content([
                        f"Listen to this audio. The user is trying to say: '{target_sentence}'. "
                        f"1. Write down exact words you heard. "
                        f"2. Give a pronunciation accuracy score out of 100%. "
                        f"3. Give short feedback in Bengali on how to improve.",
                        {"mime_type": "audio/wav", "data": audio_bytes}
                    ])
                    st.success("ফলাফল:")
                    st.write(response.text)
                except Exception as e:
                    st.error(f"সমস্যা হয়েছে: {e}")
        else:
            st.warning("ভয়েস চেক করার জন্য বামপাশের সাইডবারে আপনার Gemini API Key দিন।")

# --- ট্যাব ৩: AI টিউটরের সাথে চ্যাট ---
with tab3:
    st.subheader("🤖 AI টিউটরের সাথে ইংরেজিতে কথা বলুন")
    st.write("ইংরেজিতে যেকোনো প্রশ্ন বা বাক্য লিখুন। AI উত্তর দেবে এবং ভুল থাকলে শুধরে দেবে।")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Write something in English..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        if api_key:
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel("gemini-1.5-flash")
                system_prompt = (
                    "You are a friendly Spoken English tutor for a Bengali speaker. "
                    "1. Reply naturally to the user's message in simple English to keep the conversation going. "
                    "2. If the user made any grammatical or spelling mistake, politely point it out and show the correct sentence with a brief explanation in Bengali."
                )
                response = model.generate_content(f"{system_prompt}\n\nUser: {prompt}")
                reply = response.text
                
                st.session_state.messages.append({"role": "assistant", "content": reply})
                with st.chat_message("assistant"):
                    st.markdown(reply)
            except Exception as e:
                st.error(f"API সমস্যা: {e}")
        else:
            st.warning("চ্যাট করার জন্য সাইডবারে আপনার Gemini API Key দিন।")

# --- ট্যাব ৪: গ্রামার ও ভোকাবুলারি কুইজ ---
with tab4:
    st.subheader("📝 নিজেকে যাচাই করুন (Quiz)")
    
    q1 = st.radio(
        "১. শূন্যস্থান পূরণ করুন: She _____ to school every day.",
        ["go", "goes", "going", "gone"],
        index=None
    )
    q2 = st.radio(
        "২. 'Inevitable' শব্দের সঠিক বাংলা অর্থ কী?",
        ["অসম্ভব", "অনিবার্য", "অপ্রয়োজনীয়", "আকস্মিক"],
        index=None
    )
    
    if st.button("উত্তর জমা দিন"):
        score = 0
        if q1 == "goes":
            score += 1
        if q2 == "অনিবার্য":
            score += 1
            
        st.success(f"আপনার স্কোর: ২ এর মধ্যে {score}")
        if score == 2:
            st.balloons()
        else:
            st.info("সঠিক উত্তর: ১. goes | ২. অনিবার্য")
