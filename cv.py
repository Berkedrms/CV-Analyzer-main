# cv.py - CV analiz aracı (Streamlit)

import re
from io import BytesIO

import pdfplumber
import streamlit as st


def extract_text_from_pdf(uploaded_file) -> str:
    """Streamlit UploadedFile -> text"""
    data = uploaded_file.getvalue()
    text = ""
    with pdfplumber.open(BytesIO(data)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text += page_text + "\n"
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


def generate_feedback(sections: dict, language: str) -> list[str]:
    feedback = []

    if language == "english":
        if not sections.get("experience", False):
            feedback.append("Your resume is missing a 'Work Experience' section. Add it to highlight your background.")
        else:
            feedback.append("Work Experience is present. Keep it reverse-chronological and quantify impact where possible.")

        if not sections.get("education", False):
            feedback.append("Your resume is missing an 'Education' section. Add degrees, institutions, dates.")
        else:
            feedback.append("Education is present. List most recent first.")

        if not sections.get("skills", False):
            feedback.append("Your resume lacks a 'Skills' section. Add technical + soft skills.")
        else:
            feedback.append("Skills section looks good. Consider grouping (e.g., Backend/Frontend/Tools).")

        if not sections.get("projects", False):
            feedback.append("No Projects/Accomplishments found. Add 2–4 key projects with outcomes.")
        else:
            feedback.append("Projects section is present. Emphasize results (metrics, users, performance gains).")

    elif language == "turkish":
        if not sections.get("experience", False):
            feedback.append("CV’nizde 'İş Deneyimi' bölümü yok. Profesyonel geçmişinizi vurgulamak için ekleyin.")
        else:
            feedback.append("İş Deneyimi mevcut. Ters kronolojik sıralayın, çıktıları/etkileri ölçülebilir yazın.")

        if not sections.get("education", False):
            feedback.append("CV’nizde 'Eğitim' bölümü eksik. Okul, bölüm, tarih bilgilerini ekleyin.")
        else:
            feedback.append("Eğitim bölümü mevcut. En yeniden başlayarak geriye doğru sıralayın.")

        if not sections.get("skills", False):
            feedback.append("CV’nizde 'Beceriler' bölümü eksik. Teknik ve soft skill’leri listeleyin.")
        else:
            feedback.append("Beceriler iyi. Teknolojileri kategori kategori ayırmak okunabilirliği artırır.")

        if not sections.get("projects", False):
            feedback.append("Projeler/Başarılar bölümü yok. 2–4 proje ekleyip sonuç/etki belirtin.")
        else:
            feedback.append("Projeler mevcut. Her projede sonuç/etkiyi (metrik) vurgulayın.")

    else:
        feedback.append("CV dili belirlenemedi. İngilizce/Türkçe başlıklar içeren bir CV ile tekrar deneyin.")

    return feedback


def create_dashboard():
    st.title("CV Analiz Aracı")
    st.write("Bir CV yükleyin (PDF) ve analiz sonuçlarını görün.")

    language_choice = st.selectbox("Geri bildirim dili:", ("Türkçe", "İngilizce"))
    uploaded_file = st.file_uploader("CV Yükle (PDF)", type=["pdf"])

    if uploaded_file is not None:
        with st.spinner("Analiz ediliyor..."):
            text = extract_text_from_pdf(uploaded_file)
            detected_language = detect_language(text)

            chosen_language = "turkish" if language_choice == "Türkçe" else "english"
            sections = analyze_resume_structure(text, detected_language)
            feedback = generate_feedback(sections, chosen_language)

        st.header("Analiz Sonuçları ve Öneriler")
        for s in feedback:
            st.write(f"- {s}")

        st.subheader("Algılanan Dil & Bölümler")
        st.write({"detected_language": detected_language, "sections": sections})

        st.subheader("Çıkarılan Metin")
        st.text(text)


if __name__ == "__main__":
    create_dashboard()
