# NoteWise — AI Notes Summarizer

NoteWise is an academic document workspace that converts lecture notes, research articles and study documents into concise, structured study notes.

## Two ways to run the project

### Streamlit application (assignment submission)
- Entry point: `app.py`
- Deployment platform: Streamlit Community Cloud
- Features: account registration/login, private per-user library, PDF/DOCX/TXT upload, pasted text, extracted-text preview, summary length and format selection, keywords, key points, and PDF/DOCX/TXT export.

### Static web interface
- Entry point: `index.html`
- Designed for GitHub Pages and runs in the browser.
- Uses browser-based PDF/DOCX extraction and local storage. Optional Supabase setup is documented separately.
- GitHub Pages cannot run the Python Streamlit backend.

## Streamlit setup

Python 3.11 is recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Deploy on [Streamlit Community Cloud](https://share.streamlit.io/):
1. Sign in with GitHub and authorize repository access.
2. Create an app from `UmairKhan54-bit/notessummarizer`.
3. Select branch `main` and main file `app.py`.
4. Deploy.

Official deployment guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## Summarization method

The Python app uses a transparent extractive baseline:
1. Normalize whitespace and split source text into sentence candidates.
2. Build TF-IDF vectors for sentence chunks.
3. Score sentence importance by aggregate cosine similarity, with a small edge-position prior.
4. Select a configurable proportion of high-scoring sentences and restore their original order.
5. Extract frequent non-stopword terms as keywords.

The chunk size is configurable in the Streamlit workspace. This implementation is not a generative Transformer and does not claim to paraphrase or generate facts.

## Dataset selection and responsible use

The app accepts permitted user-provided lecture documents. For a reproducible benchmark, the assignment suggests:
- SciTLDR: https://huggingface.co/datasets/allenai/scitldr
- arXiv summarization: https://huggingface.co/datasets/ccdv/arxiv-summarization

Use a manageable subset, record the dataset version, license, number of examples and split. SciTLDR references are very short and may not align with structured study-note goals. arXiv summarization is larger and can require substantial storage and compute. Do not treat AI-generated summaries as ground truth.

## Evaluation

A CSV template is provided at `data/evaluation_template.csv`. Fill it with permitted source documents and human-written reference summaries, then run:

```bash
python evaluate.py data/your_evaluation.csv
```

The script reports ROUGE-1, ROUGE-2 and ROUGE-L F1 averages. Scores are meaningful only when the dataset, references and evaluation split are documented. No benchmark score is claimed until a real evaluation dataset has been supplied and run.

Human review checklist:
- Factual consistency: summary claims are supported by the source.
- Coverage: central ideas are represented.
- Readability: the notes are clear and coherent.
- Conciseness: low-value repetition is reduced.
- Faithfulness: no unsupported facts are added.

## Tests and CI

Run locally:

```bash
pip install -r requirements.txt pytest
python -m compileall -q app.py summarizer_core.py evaluate.py
pytest
```

GitHub Actions runs Python compilation and unit tests on pushes and pull requests. Test coverage includes sentence splitting, keywords, ranking, summary lengths and styles, order preservation, invalid inputs and chunk-size validation.

## Technologies

Python, Streamlit, scikit-learn, TF-IDF, cosine similarity, PyPDF, python-docx, ReportLab, SQLite, pytest and ROUGE.

## Limitations and deployment notes

- Scanned/image-only PDFs require OCR; OCR is not included.
- Complex tables, equations and multi-column layouts may extract imperfectly.
- Extractive summaries can miss context and do not paraphrase.
- SQLite on Streamlit Community Cloud local storage is not durable across restarts/redeployments. Use a managed PostgreSQL/Supabase database for persistent multi-user storage.
- The included SQLite password hashing is a teaching prototype, not a substitute for managed production authentication.
- Do not upload confidential or sensitive documents to this academic prototype.
- GitHub Pages is static hosting; use Streamlit Community Cloud for the Python application.
