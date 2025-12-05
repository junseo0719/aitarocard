import streamlit as st
import google.generativeai as genai
from deep_translator import GoogleTranslator
import asyncio
import edge_tts
import random
import os
import base64  # <--- 음악 강제 재생을 위해 추가된 도구

# ==========================================
# 🔑 네가 방금 만든 키 (수정 X)
# ==========================================
GEMINI_API_KEY = "AIzaSyA4LG40AZFMXqfoNXvXPsxLbvyxporYxD8"
genai.configure(api_key=GEMINI_API_KEY)

# ------------------------------------------

# 1. Gemini (지능)
def ask_gemini(prompt):
    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"죄송합니다. 에러가 발생했습니다: {str(e)}"

# 2. 번역기
def translate_to_english(text):
    try:
        return GoogleTranslator(source='auto', target='en').translate(text)
    except:
        return text 

# 3. 화가
def get_image_url(prompt_text):
    formatted = prompt_text.replace(" ", "%20")
    seed = random.randint(0, 9999)
    return f"https://image.pollinations.ai/prompt/Tarot%20card%20style%20{formatted}?seed={seed}&width=512&height=768&nologo=true"

# 4. 성우
async def text_to_speech(text, voice, filename):
    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(filename)
    except:
        pass

# ==========================================
# 🎵 [기능] 배경음악 강제 자동 재생 함수
# ==========================================
def autoplay_audio(file_path: str):
    with open(file_path, "rb") as f:
        data = f.read()
        b64 = base64.b64encode(data).decode()
        md = f"""
            <audio controls autoplay loop>
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
            """
        st.markdown(
            md,
            unsafe_allow_html=True,
        )

# ==========================================
# ✨ [디자인] 별이 잘 보이는 배경 설정
# ==========================================
def set_bg_hack_url():
    bg_url = "https://images.unsplash.com/photo-1419242902214-272b3f66ee7a?q=80&w=2013&auto=format&fit=crop"
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: linear-gradient(rgba(0, 0, 0, 0.3), rgba(0, 0, 0, 0.3)), url("{bg_url}");
            background-attachment: fixed;
            background-size: cover;
        }}
        h1, h2, h3, h4, h5, h6, p, div, span, label, li {{
            color: #ffffff !important;
            text-shadow: 2px 2px 4px #000000;
            font-weight: 500;
        }}
        .stTextInput > div > div > input {{
            color: white;
            background-color: rgba(0, 0, 0, 0.5);
            border: 1px solid #aaa;
        }}
        .stButton>button {{
            background-color: rgba(255, 255, 255, 0.2);
            color: white;
            border: 1px solid white;
        }}
        .stButton>button:hover {{
            background-color: rgba(255, 255, 255, 0.4);
            color: white;
        }}
        /* 오디오 플레이어 스타일 */
        audio {{
            width: 100%;
            height: 40px;
            opacity: 0.8;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# ------------------------------------------

# 🖥️ 화면 구성
st.set_page_config(page_title="AI 운명 상담소", page_icon="🔮", layout="wide")

set_bg_hack_url()

st.title("🔮 AI 타로 상담소")
st.write("별들이 당신의 운명을 비춰줍니다.")

# 5. DJ (HTML 해킹 방식으로 재생)
if os.path.exists("bgm.mp3"):
    # 새로 만든 강력한 함수 사용!
    autoplay_audio("bgm.mp3")
else:
    st.caption("🎵 (폴더에 bgm.mp3를 넣으면 배경음악이 나옵니다)")

user_input = st.text_input("당신의 고민을 적어주세요...")

if st.button("운명 확인하기"):
    if user_input:
        
        # 1. 점술가 해석
        with st.spinner('🔮 별들의 목소리를 듣는 중...'):
            tarot_prompt = f"""
            당신은 별을 보며 점을 치는 신비로운 점술가입니다. 
            사용자의 고민: "{user_input}"
            
            1. 메이저 타로 카드 중 하나를 정해서 이름과 의미를 알려주세요.
            2. 답변의 길이는 7줄 이상으로 아주 자세하고 풍부하게 작성하세요.
            3. 해석에는 '별들의 속삭임', '밤하늘의 인도' 같은 표현을 써서 신비롭게 말해주세요.
            4. 말투는 "~군요", "~합니다" 같이 차분하고 따뜻한 말투를 쓰세요.
            """
            tarot_res = ask_gemini(tarot_prompt)

        # 2. 조언 생성
        with st.spinner('🧑‍🏫 길을 찾는 중...'):
            advice_prompt = f"""
            당신은 현실적인 인생 조언가입니다.
            방금 나온 점괘 내용: "{tarot_res}"
            
            이 점괘를 바탕으로, 당장 실천할 수 있는 구체적인 행동 지침 1가지를 명확하게 추천해주세요.
            """
            advice_res = ask_gemini(advice_prompt)
        
        # 3. 그림 생성
        with st.spinner('🎨 별자리를 그리는 중...'):
            eng_prompt = translate_to_english(f"Mystical tarot card representing {user_input}, starry night background, galaxy, sparkling")
            img_url = get_image_url(eng_prompt)

        # 화면 출력
        st.divider()
        col1, col2, col3 = st.columns([1, 1.5, 1.5])
        
        with col1:
            st.image(img_url, caption="당신의 운명 카드")
            
        with col2:
            st.subheader("🧙‍♀️ 별들의 해석")
            st.write(tarot_res)
            asyncio.run(text_to_speech(tarot_res, "ko-KR-SunHiNeural", "tarot.mp3"))
            if os.path.exists("tarot.mp3"):
                st.audio("tarot.mp3")

        with col3:
            st.subheader("🧭 현실적인 조언")
            st.info(advice_res)
            asyncio.run(text_to_speech(advice_res, "ko-KR-InJoonNeural", "advice.mp3"))
            if os.path.exists("advice.mp3"):
                st.audio("advice.mp3")
            
    else:
        st.warning("고민을 입력해주세요.")