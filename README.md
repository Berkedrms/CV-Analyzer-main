# Corevia CV Analyzer

**Upload a résumé as PDF and see what is missing.** Works in Turkish and English.

![CV Analyzer](docs/screenshot.png)

## What it does

- Extracts the text of a PDF résumé
- Detects whether the résumé is in Turkish or English
- Checks for experience, education, skills and project sections
- Gives concrete suggestions for each section

There are two versions: `cv.py` works offline with rules, and `cv_ai.py` asks Google Gemini for more detailed feedback.

## Run it

```bash
git clone https://github.com/Berkedrms/corevia-cv-analyzer.git
cd corevia-cv-analyzer
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
python run_app.py
```

For the Gemini version, set `GEMINI_API_KEY` in your environment and run `streamlit run cv_ai.py`. In that version the résumé text is sent to Google.

## Türkçe

PDF olarak yüklediğin CV'yi inceler, eksik bölümleri bulur ve öneri verir. `cv.py` internetsiz çalışır, `cv_ai.py` ise Gemini kullanır.

---
Built by [Berke Durmuş](https://github.com/Berkedrms) · Python, Streamlit, pdfplumber

Released under the [MIT License](LICENSE).
