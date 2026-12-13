import streamlit as st
import google.generativeai as genai
from gtts import gTTS
import io
import json
import os

# পেজ কনফিগারেশন (এটিই মোবাইল ইনস্টল আইকন হিসেবে কাজ করবে)
st.set_page_config(
    page_title="Advance Spoken English Master", 
    page_icon="logo.jpg" if os.path.exists("logo.jpg") else "🗣️", 
    layout="centered"
)
import streamlit.components.v1 as components

# মোবাইল হোম স্ক্রিন আইকন হিসেবে logo.jpg সেট করা
st.markdown(
    """
    <link rel="apple-touch-icon" href="app/static/logo.jpg">
    <link rel="icon" type="image/jpeg" href="app/static/logo.jpg">
    """,
    unsafe_allow_html=True
)

# লোগো এবং টাইটেল প্রদর্শন
col_logo, col_title = st.columns([1, 4])
with col_logo:
    if os.path.exists("logo.jpg"):
        st.image("logo.jpg", width=90)
with col_title:
    st.title("AI Spoken English Master")
    st.caption("আপনার ব্যক্তিগত ইংরেজি শেখার স্মার্ট সহকারী")

# Streamlit Secrets থেকে স্থায়ীভাবে API Key লোড করা
api_key = st.secrets.get("GEMINI_API_KEY", "")

# টেক্সট থেকে অডিও তৈরির ফাংশন
def text_to_speech(text):
    tts = gTTS(text=text, lang='en')
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    return audio_fp

# AI দিয়ে নতুন বাক্য তৈরির ফাংশন
def generate_new_sentences(topic):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"""
    Generate 5 useful, natural daily spoken English sentences related to the topic: '{topic}'.
    Provide their natural Bengali translations.
    Return ONLY a valid JSON list of objects with keys "en" and "bn". Do not include markdown formatting like ```json.
    Example: [{{"en": "How are you?", "bn": "আপনি কেমন আছেন?"}}]
    """
    response = model.generate_content(prompt)
    clean_text = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(clean_text)

# AI দিয়ে নতুন কুইজ তৈরির ফাংশন
def generate_new_quiz(level):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"""
    Create 3 multiple-choice questions (MCQ) for a Bengali speaker learning English at '{level}' level.
    Include grammar and vocabulary questions.
    Return ONLY a valid JSON list of objects with keys:
    "question" (string, instructions can be in Bengali/English),
    "options" (list of 4 strings),
    "answer" (exact matching string from options),
    "explanation" (short explanation in Bengali).
    Do not include markdown formatting like ```json.
    """
    response = model.generate_content(prompt)
    clean_text = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(clean_text)

# ৪টি ফিচারের জন্য ৪টি ট্যাব
tab1, tab2, tab3, tab4 = st.tabs([
    "📚 প্রতিদিনের বাক্য", 
    "🎤 ভয়েস প্র্যাকটিস", 
    "🤖 AI টিউটর চ্যাট", 
    "📝 আনলিমিটেড কুইজ"
])

# --- ট্যাব ১: প্রতিদিনের ইংরেজি বাক্য ---
with tab1:
    st.subheader("প্রতিদিনের ব্যবহৃত ইংরেজি বাক্য ও বাংলা অর্থ")
    
    if "sentences_list" not in st.session_state:
        st.session_state.sentences_list = [
            {"en": "How is everything going?", "bn": "সবকিছু কেমন চলছে?"},
            {"en": "Could you please repeat that?", "bn": "আপনি কি দয়া করে ওটা আবার বলবেন?"},
            {"en": "I am looking forward to meeting you.", "bn": "আমি আপনার সাথে দেখা করার অপেক্ষায় আছি।"},
            {"en": "It doesn't matter at all.", "bn": "এতে কিছু যায় আসে না।"},
            {"en": "Let me think about it.", "bn": "আমাকে এটা নিয়ে একটু ভাবতে দিন।"}
        ]

    col_t1, col_t2 = st.columns([2, 1])
    with col_t1:
        topic = st.selectbox(
            "টপিক বেছে নিন:",
            ["দৈনন্দিন কথোপকথন (Daily Life)", "অফিস ও ইন্টারভিউ (Office & Interview)", "ভ্রমণ ও রাস্তাঘাট (Travel)", "রেস্তোরাঁ ও কেনাকাটা (Restaurant & Shopping)", "ফোনে কথা বলা (Phone Call)"]
        )
    with col_t2:
        st.write("")
        st.write("")
        if st.button("🔄 নতুন বাক্য আনুন", use_container_width=True):
            if api_key:
                with st.spinner("AI নতুন বাক্য তৈরি করছে..."):
                    try:
                        st.session_state.sentences_list = generate_new_sentences(topic)
                    except Exception as e:
                        st.error("নতুন বাক্য লোড করতে সমস্যা হয়েছে, আবার চেষ্টা করুন।")
            else:
                st.error("API Key সেট করা নেই।")

    for idx, item in enumerate(st.session_state.sentences_list):
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"**{item['en']}**")
                st.write(f"বাংলা: {item['bn']}")
            with col2:
                if st.button("🔊 শুনুন", key=f"audio_{idx}_{item['en'][:5]}"):
                    audio_bytes = text_to_speech(item['en'])
                    st.audio(audio_bytes, format="audio/mp3")

# --- ট্যাব ২: ভয়েস প্র্যাকটিস (Speaking) ---
with tab2:
    st.subheader("🎤 কথা বলে উচ্চারণ চেক করুন")
    practice_options = [s["en"] for s in st.session_state.sentences_list]
    target_sentence = st.selectbox("প্র্যাকটিস করার জন্য একটি বাক্য বেছে নিন:", practice_options)
    
    st.info(f"নিচের বাক্যটি স্পষ্টভাবে বলুন: **{target_sentence}**")
    
    audio_value = st.audio_input("মাইক্রোফোন বাটনে ক্লিক করে কথা বলুন")
    
    if audio_value:
        st.audio(audio_value)
        if api_key:
            with st.spinner("আপনার ভয়েস বিশ্লেষণ করা হচ্ছে..."):
                try:
                    genai.configure(api_key=api_key)
                    model = genai.GenerativeModel("gemini-1.5-flash")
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
            st.error("API Key সেট করা নেই।")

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
            st.error("API Key সেট করা নেই।")

# --- ট্যাব ৪: আনলিমিটেড AI কুইজ ---
with tab4:
    st.subheader("📝 আনলিমিটেড গ্রামার ও ভোকাবুলারি কুইজ")
    
    if "quiz_data" not in st.session_state:
        st.session_state.quiz_data = [
            {
                "question": "১. শূন্যস্থান পূরণ করুন: She _____ to school every day.",
                "options": ["go", "goes", "going", "gone"],
                "answer": "goes",
                "explanation": "Subject 'She' (Third person singular) হওয়ায় Present Indefinite Tense-এ verb-এর সাথে 'es' যুক্ত হয়েছে।"
            },
            {
                "question": "২. 'Inevitable' শব্দের সঠিক বাংলা অর্থ কী?",
                "options": ["অসম্ভব", "অনিবার্য", "অপ্রয়োজনীয়", "আকস্মিক"],
                "answer": "অনিবার্য",
                "explanation": "Inevitable অর্থ যা এড়ানো যায় না বা অনিবার্য।"
            }
        ]

    col_q1, col_q2 = st.columns([2, 1])
    with col_q1:
        level = st.selectbox("কুইজের লেভেল বেছে নিন:", ["Beginner (সহজ)", "Intermediate (মাঝারি)", "Advanced (কঠিন)"])
    with col_q2:
        st.write("")
        st.write("")
        if st.button("🔄 নতুন কুইজ তৈরি করুন", use_container_width=True):
            if api_key:
                with st.spinner("AI নতুন প্রশ্ন তৈরি করছে..."):
                    try:
                        st.session_state.quiz_data = generate_new_quiz(level)
                    except Exception as e:
                        st.error("নতুন কুইজ তৈরি করতে সমস্যা হয়েছে, আবার চেষ্টা করুন।")
            else:
                st.error("API Key সেট করা নেই।")

    user_answers = []
    for i, q in enumerate(st.session_state.quiz_data):
        ans = st.radio(f"**{q['question']}**", q["options"], index=None, key=f"q_{i}_{q['question'][:10]}")
        user_answers.append(ans)
        
    if st.button("উত্তর জমা দিন"):
        score = 0
        total = len(st.session_state.quiz_data)
        for i, q in enumerate(st.session_state.quiz_data):
            if user_answers[i] == q["answer"]:
                score += 1
                st.success(f"প্রশ্ন {i+1}: সঠিক উত্তর! ({q['answer']})")
            else:
                st.error(f"প্রশ্ন {i+1}: ভুল হয়েছে। সঠিক উত্তর: **{q['answer']}**")
