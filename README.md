# NoteWise — AI Notes Summarizer

A Streamlit academic project that turns long study documents into structured study notes.

## Features
- Account registration, login and logout
- Per-account saved summary library
- PDF, DOCX and TXT upload, plus pasted text
- Extracted-source preview and whitespace cleanup
- Short, medium and long summaries
- Structured notes, bullet points and paragraph formats
- Key sentence and keyword extraction
- PDF, DOCX and TXT exports
- Methodology, dataset guidance, evaluation checklist and limitations

## Run locally
Python 3.10–3.12 is recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Sign in at https://share.streamlit.io/ with GitHub.
2. Authorize Community Cloud to access this repository. This repository is private; grant access under Settings → Linked accounts → Source control.
3. Create an app using repository `UmairKhan54-bit/notessummarizer`, branch `main`, and entrypoint `app.py`.
4. Deploy.

Official guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## Dataset and research source
The app processes user-provided permitted lecture and study documents. For benchmark evaluation, select a manageable, documented subset of Hugging Face SciTLDR: https://huggingface.co/datasets/allenai/scitldr . Alternative: https://huggingface.co/datasets/ccdv/arxiv-summarization .

Record dataset version, license, sample count and split. Do not treat AI-generated summaries as ground truth.

## NLP approach
This implementation is an explainable extractive baseline: normalize whitespace, split text into sentences, represent sentences using TF-IDF, rank by aggregate cosine similarity, select a configurable proportion of sentences and restore source order. Frequent non-stopword terms are extracted as keywords. It is not a generative Transformer model and does not claim to paraphrase.

## Evaluation
Use a human checklist for factual consistency, coverage, readability, conciseness and unsupported facts. Test short/long inputs, all supported formats, malformed files, encrypted PDFs, duplicate signup, invalid login and per-user library isolation. For quantitative benchmark results, compare with reference summaries using ROUGE or another documented metric; do not report scores until actually measured.

## Limitations
- Scanned PDFs require OCR; OCR is not included.
- Complex tables, equations and layouts may not extract perfectly.
- Extractive summaries can miss context and do not generate paraphrases.
- SQLite local storage on Community Cloud is not a durable production database and may be lost on restart/redeploy.
- This academic prototype is not a secure production document vault. Do not upload confidential documents.

## Stack
Python · Streamlit · scikit-learn · PyPDF · python-docx · ReportLab · SQLite
