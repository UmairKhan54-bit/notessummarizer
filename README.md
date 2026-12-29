# NoteWise — AI Notes Summarizer

A browser-based notes summarizer built for the PFAI final-term project. Upload PDF, DOCX or TXT documents, paste text, preview extracted content, generate structured study notes, extract key terms and points, save notes, and export to TXT/PDF/DOCX.

## GitHub Pages
After enabling Pages, the site URL is https://umairkhan54-bit.github.io/notessummarizer/

## Features
- PDF, DOCX and TXT extraction (PDF.js and Mammoth.js).
- Pasted text, source preview, title, summary length and style controls.
- Transparent extractive baseline: sentence ranking using term frequency and sentence position, preserving original order.
- Structured summary, key points and key terms.
- Long-input sentence ranking.
- Save/load history in browser local storage.
- Optional Supabase authentication and per-user cloud storage.
- TXT, PDF and DOCX export.
- Responsive UI and validation/error states.

## Run locally
Serve this folder with any static server, e.g. `python -m http.server 8000`, then open http://localhost:8000.

## GitHub Pages setup
Go to **Settings → Pages**, select **Deploy from a branch**, branch `main`, folder `/(root)`, then Save. The included Actions workflow can also publish the root directory.

## Optional private accounts
GitHub Pages is static hosting and cannot host a private Python backend or protect secrets embedded in frontend code. To enable cloud accounts:
1. Create a Supabase project.
2. Run `supabase/schema.sql` in its SQL Editor.
3. Copy `supabase-config.example.js` to `supabase-config.js`, add project URL and anon/public key.
4. Enable email/password authentication.
5. Keep Row Level Security enabled. Never expose a service-role key in browser code.

Without Supabase configuration, local mode saves notes only in the current browser's local storage.

## Dataset selection and evaluation
The assessment suggests Hugging Face SciTLDR (about 5.4K TLDR summaries over 3.2K scientific papers) and arXiv summarization as an alternative. SciTLDR references are very short and may not match structured study-note goals; arXiv is larger, so select a manageable subset. This repository does not redistribute either dataset. Create a permitted lecture-note evaluation set with human-written references; do not treat AI-generated references as ground truth.

- [SciTLDR](https://huggingface.co/datasets/allenai/scitldr)
- [arXiv summarization](https://huggingface.co/datasets/ccdv/arxiv-summarization)

Evaluate factual consistency, coverage, readability and conciseness. Test short/long inputs, empty documents, malformed files, unsupported extensions and page breaks. Scanned PDFs require OCR, which is not included.

## Technology
HTML, CSS, JavaScript, PDF.js, Mammoth.js, docx, jsPDF, optional Supabase JS SDK and GitHub Pages.

## Limitations
The current implementation is extractive, not a generative LLM. It selects source sentences and does not invent paraphrased content, but may be less fluent or miss context. Add any generative model through a server-side function; do not place private API keys in GitHub Pages JavaScript.
