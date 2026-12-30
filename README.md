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
- Its lightweight browser summarizer uses a frequency-based sentence-ranking heuristic; it is **not the same implementation** as the Python TF-IDF cosine-similarity baseline below.
- GitHub Pages cannot run the Python Streamlit backend. For the assessed TF-IDF workflow, use the Streamlit application (`app.py`).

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

The app accepts permitted user-provided lecture documents. The project benchmarks against the official **SciTLDR Abstract** test split:
- Dataset card: https://huggingface.co/datasets/allenai/scitldr
- Official repository: https://github.com/allenai/scitldr
- License: Apache License 2.0 (see the official repository LICENSE)
- Split: test; 618 examples
- Input: each record's source sentence list joined into the abstract
- References: human-written target summaries supplied for each paper
- Download: `python scripts/download_scitldr.py` downloads the official JSONL and validates the 618-record count and source/target fields.

This benchmark is evaluation only; the TF-IDF method is not trained on SciTLDR. SciTLDR summaries are short scientific TLDRs, so results do not automatically generalize to lecture notes. The full benchmark workflow is defined in `.github/workflows/scitldr-benchmark.yml`.

## Evaluation

Run the official SciTLDR benchmark:

```bash
python scripts/download_scitldr.py
python evaluate.py --scitldr-jsonl data/scitldr_abstract_test.jsonl --output evaluation_results.json
```

The evaluator reports macro-averaged ROUGE-1, ROUGE-2 and ROUGE-L F1. It scores each generated summary against every human target and takes the maximum F1 per metric per example. This multi-reference policy is recorded in the report and is not directly comparable to single-reference published scores.

For a separate classroom-domain test, fill `data/evaluation_template.csv` with permitted lecture documents and human-written references, then run `python evaluate.py --csv data/your_evaluation.csv`.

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
