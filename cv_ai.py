# cv_ai.py - Gemini ile CV analiz (Streamlit)

import os
import re
from io import BytesIO

import pdfplumber
import streamlit as st
import google.generativeai as genai


def extract_text_from_pdf(uploaded_file) -> str:
    data = uploaded_file.getvalue()
    text = ""
    with pdfplumber.open(BytesIO(data)) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"
    return text.strip()


def detect_language(text: str) -> str:
    if re.search(r"(experience|education|skills|projects)", text, re.I):
        return "english"
    if re.search(r"(deneyim|eğitim|beceriler|projeler)", text, re.I):
        return "turkish"
    return "unknown"


def analyze_resume_structure(text: str, language: str) -> dict:
    if language == "english":
        return {
            "experience": bool(re.search(r"(experience|work history|employment)", text, re.I)),
            "education": bool(re.search(r"(education|academic)", text, re.I)),
            "skills": bool(re.search(r"(skills|expertise|proficiencies)", text, re.I)),
            "projects": bool(re.search(r"(projects|accomplishments)", text, re.I)),
        }
    if language == "turkish":
        return {
            "experience": bool(re.search(r"(deneyim|iş geçmişi|çalışma geçmişi)", text, re.I)),
            "education": bool(re.search(r"(eğitim|akademik)", text, re.I)),
            "skills": bool(re.search(r"(beceriler|uzmanlık|yetenekler)", text, re.I)),
            "projects": bool(re.search(r"(projeler|başarılar)", text, re.I)),
        }
    return {}


def generate_feedback_with_genai(
    text: str,
    sections: dict,
    feedback_language: str,
    api_key: str,
    model_name: str = "gemini-1.5-flash",
) -> list[str]:
    genai.configure(api_key=api_key)

    prompt = f"""
Aşağıdaki CV içeriğini analiz et.
1) Eksik bölümleri tespit et (Deneyim/Eğitim/Beceriler/Projeler)
2) Her eksik bölüm için kısa, uygulanabilir öneriler ver
3) Varsa mevcut bölümlerde format geliştirme önerileri ver
4) Çıktıyı madde madde yaz

CV İçeriği:
{text}

Algılanan Bölümler:
{sections}

Geri Bildirim Dili: {feedback_language}
""".strip()

    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        out = (response.text or "").strip()
        if not out:
            return ["Model boş yanıt döndürdü. Lütfen tekrar deneyin."]
        return [line.strip("-• ").strip() for line in out.splitlines() if line.strip()]
    except Exception as e:
        return [f"Google Generative AI API hatası: {e}"]


def create_dashboard():
    st.title("CV Analiz Aracı (Gemini)")
    st.write("PDF yükleyin, Gemini ile öneri alın.")

    language_choice = st.selectbox("Geri bildirim dili:", ("Türkçe", "İngilizce"))
    model_choice = st.selectbox("Model:", ("gemini-1.5-flash", "gemini-1.5-pro"))

    uploaded_file = st.file_uploader("CV Yükle (PDF)", type=["pdf"])

    # API Key: Env’den al
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        st.info("GEMINI_API_KEY ortam değişkeni tanımlı değil. Aşağıdaki 'Çalıştırma' bölümündeki komutla set edebilirsin.")
        return

    if uploaded_file is not None:
        with st.spinner("Analiz ediliyor..."):
            text = extract_text_from_pdf(uploaded_file)
            detected_language = detect_language(text)
            sections = analyze_resume_structure(text, detected_language)

            feedback_language = "turkish" if language_choice == "Türkçe" else "english"
            feedback = generate_feedback_with_genai(
                text=text,
                sections=sections,
                feedback_language=feedback_language,
                api_key=api_key,
                model_name=model_choice,
            )

        st.header("Gemini Geri Bildirimleri")
        for s in feedback:
            st.write(f"- {s}")

        st.subheader("Algılanan Dil & Bölümler")
        st.write({"detected_language": detected_language, "sections": sections})

        st.subheader("Çıkarılan Metin")
        st.text(text)


if __name__ == "__main__":
    create_dashboard()
