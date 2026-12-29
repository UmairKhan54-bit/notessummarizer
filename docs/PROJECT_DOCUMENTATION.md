# NoteWise — Project Documentation

## 1. Project overview
NoteWise is an academic document workspace that extracts text from study documents and produces concise, structured study notes. It supports PDF, DOCX and TXT input, pasted text, adjustable summary length, multiple output styles, keyword extraction, saved notes and exports.

The repository contains two distinct front ends:
- **Static website** — `index.html`, published with GitHub Pages. Document extraction and summarization run in the browser.
- **Python application** — `app.py`, intended for Streamlit Community Cloud. It provides Python-based extraction, SQLite accounts/library and document exports.

GitHub Pages cannot execute Python or host the Streamlit runtime.

## 2. Main technologies and libraries

### Python / Streamlit application
| Library / technology | Purpose |
|---|---|
| Python 3.11 | Main programming language |
| Streamlit 1.41.1 | Interactive web application, forms, upload controls and downloads |
| scikit-learn 1.6.1 | TF-IDF vectorization, English stop-word list and cosine similarity |
| pypdf 5.1.0 | Extracts text from PDF files |
| python-docx 1.1.2 | Reads DOCX documents and creates DOCX exports |
| ReportLab 4.2.5 | Creates PDF summary exports |
| pandas 2.2.3 | Data handling and evaluation support |
| rouge-score 0.1.2 | ROUGE summarization evaluation metrics |
| SQLite (Python standard library) | Stores prototype user accounts and saved documents |
| hashlib, hmac, secrets (standard library) | Salted PBKDF2-HMAC password hashing and secure comparisons |
| pytest | Automated unit tests |

Pinned versions are listed in `requirements.txt`.

### Static browser application
| Library / technology | Purpose |
|---|---|
| HTML5 | Page structure and document controls |
| CSS3 | Responsive layout and visual styling |
| JavaScript | Browser-side application logic |
| PDF.js 3.11.174 | Reads text from PDF files in the browser |
| Mammoth.js 1.8.0 | Extracts text from DOCX files |
| docx.js 8.5.0 | Generates DOCX downloads |
| jsPDF 2.5.1 | Generates PDF downloads |
| Supabase JavaScript client v2 (optional) | Hosted authentication/database integration when configured |
| Google Fonts: DM Sans and Manrope | Interface typography |

Browser libraries are loaded from CDNs in `index.html`. An internet connection is needed to load these external scripts.

### Transformer training / research pipeline
| Library / model | Purpose |
|---|---|
| Hugging Face Transformers 4.46.3 | Loads and fine-tunes a sequence-to-sequence model |
| FLAN-T5-small | Pretrained starting checkpoint selected for scientific summarization |
| Datasets 3.1.0 | Loads and prepares SciTLDR examples |
| Accelerate 1.1.1 | Supports model training execution |
| SentencePiece 0.2.0 | Tokenization support for T5 |
| PyTorch | Neural-network training and inference |
| rouge-score | Measures generated summary overlap with references |

The training code is in `train_transformer.py`; evaluation is in `evaluate_transformer.py`; the manually triggered GitHub Actions workflow is `.github/workflows/train-transformer.yml`.

**Important status note:** Code and workflow for fine-tuning FLAN-T5-small have been added, but this documentation does not claim that a training run completed or that trained weights are deployed. The app's current documented baseline remains TF-IDF until a successful training artifact is produced, evaluated and integrated.

## 3. How summarization works

### Current TF-IDF extractive baseline
The baseline is implemented in `summarizer_core.py`:
1. Normalize whitespace and split input into sentence candidates.
2. Remove very short sentence fragments.
3. Convert sentence text into TF-IDF vectors using scikit-learn's `TfidfVectorizer`.
4. Calculate pairwise cosine similarity between sentence vectors.
5. Score sentences by their similarity to the other sentences in their chunk.
6. Add a small positional bonus to sentences near the beginning and end of each chunk.
7. Select the highest-ranked sentences according to the requested summary length.
8. Restore the selected sentences to their original order.
9. Extract frequent non-stopword terms as keywords.

Summary ratios:
- Short: approximately 15% of candidate sentences.
- Medium: approximately 25%.
- Long: approximately 40%.

Output styles:
- Structured study notes
- Bullet points
- Paragraph

This is **extractive summarization**: it selects and rearranges original sentences. It does not independently generate paraphrases or guarantee that every selected sentence is contextually complete.

### Planned / optional fine-tuned Transformer
The added training pipeline uses FLAN-T5-small as a pretrained sequence-to-sequence model. It prepares SciTLDR Abstract training and validation pairs, tokenizes source and target text, fine-tunes the model, saves the best checkpoint, and evaluates it against the TF-IDF baseline on the held-out test set.

The model should only be described as trained after the workflow completes successfully and its artifact is available. It should only be described as integrated after application inference code and deployment have been updated.

## 4. Document input and output

Supported input:
- PDF
- DOCX
- TXT
- Pasted text

The applications enforce a 20 MB upload limit. The Python PDF reader and browser PDF.js extract embedded text; they do not perform OCR. Scanned/image-only PDFs may return no readable text. Complex tables, formulas and multi-column layouts may not extract perfectly.

Available output:
- Summary displayed in the workspace
- Key points and keywords
- PDF, DOCX and TXT downloads (depending on the application interface)

## 5. Accounts, authentication and storage

### Streamlit prototype
The Streamlit application defines a SQLite database with users and documents tables. Passwords are salted and processed using PBKDF2-HMAC-SHA256 (240,000 iterations). The library query filters documents by the current user's ID.

This is an educational prototype. Local SQLite storage on ephemeral hosting may not persist reliably across redeployments, and this authentication design is not a replacement for a production identity provider.

### Static GitHub Pages site
The static page uses browser storage for its local workspace features. A Supabase client and example configuration are included for optional hosted authentication. To enable Supabase, create a local `supabase-config.js` from `supabase-config.example.js`, supply the project URL and public anon/publishable key, enable email authentication, and configure the site's allowed redirect URLs.

Never put a Supabase service-role key or other private secret in browser code or a public repository. The SQL schema in `supabase/schema.sql` defines a notes table with row-level security policies restricting access to each user's own records. Configure and test the backend policies before relying on hosted storage.

The static browser app and Streamlit app are separate implementations; do not assume that their user accounts or saved libraries are automatically shared.

## 6. Dataset and evaluation

The project uses the official SciTLDR Abstract dataset for summarization benchmarking. The benchmark downloader is `scripts/download_scitldr.py`; the baseline evaluator is `evaluate.py`; the protocol is documented in `docs/evaluation_protocol.md`.

The existing benchmark configuration uses the held-out test split (618 examples). ROUGE-1, ROUGE-2 and ROUGE-L F1 are reported. The evaluator uses the best matching reference score per example, so this policy must be disclosed when comparing results.

SciTLDR references are very short scientific TLDRs. Results on this dataset do not necessarily predict performance on lecture notes, textbooks or long classroom documents. A separate classroom-domain evaluation with human-written references is recommended.

To run the baseline benchmark:
```bash
pip install -r requirements.txt
python scripts/download_scitldr.py
python evaluate.py --scitldr-jsonl data/scitldr_abstract_test.jsonl --output evaluation_results.json
```

To run the Transformer workflow, open the repository's **Actions** tab, select **Fine-tune NoteWise Transformer**, choose the epoch count and sample limit, and run the workflow. A sample limit of 0 means all available training pairs. The workflow uploads the model and comparison report as an artifact if all steps succeed.

## 7. Run locally

### Streamlit
```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Static website
Open `index.html` in a local web server or publish it using GitHub Pages. The repository includes a Pages workflow in `.github/workflows/pages.yml`.

## 8. Tests and continuous integration
Run:
```bash
pip install -r requirements.txt pytest
python -m compileall -q app.py summarizer_core.py evaluate.py
pytest
```
GitHub Actions workflows are located in `.github/workflows/`. They cover automated tests, baseline benchmarking, Pages publishing and the manually triggered Transformer training pipeline.

## 9. Repository guide
| Path | Description |
|---|---|
| `app.py` | Streamlit application |
| `index.html` | Static browser application |
| `auth.html` | Static sign-in / sign-up interface |
| `summarizer_core.py` | TF-IDF summarization functions |
| `evaluate.py` | Baseline evaluation |
| `train_transformer.py` | FLAN-T5 fine-tuning script |
| `evaluate_transformer.py` | Transformer vs TF-IDF evaluation |
| `scripts/download_scitldr.py` | SciTLDR dataset downloader |
| `tests/` | Automated tests |
| `docs/` | Project and evaluation documentation |
| `supabase/` | Example Supabase database schema |
| `.github/workflows/` | CI, Pages, benchmark and training workflows |
| `requirements.txt` | Python runtime dependencies |
| `requirements-transformer.txt` | Transformer training dependencies |

## 10. Limitations and future work
- Add OCR support for scanned documents.
- Complete a full Transformer fine-tuning run and retain its model artifact.
- Integrate and deploy the trained model with inference fallback to TF-IDF.
- Evaluate on lecture notes with human-written reference summaries and human quality ratings.
- Use managed persistent storage and production-grade authentication for real multi-user use.
- Add robust handling for tables, equations and multilingual documents.
- Monitor dependency and CDN versions and test on mobile browsers.

## 11. Academic integrity and claims
Describe the current system as a TF-IDF extractive summarizer with a SciTLDR benchmark. Describe FLAN-T5 as a fine-tuning pipeline until training has completed and been verified. Clearly distinguish the static GitHub Pages website from the Python Streamlit application.
