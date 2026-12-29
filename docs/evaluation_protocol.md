# Evaluation protocol

## Dataset
Use the instructor-approved subset of SciTLDR or arXiv summarization, or permitted course lecture notes with human-written reference summaries. Before evaluation, record:
- Dataset URL and exact version/revision
- License and permitted use
- Number of documents selected
- Sampling method and split
- Whether reference summaries are abstracts, TLDRs or study notes

Do not use model-generated references as ground truth. SciTLDR TLDRs are unusually short compared with structured study notes; document this domain mismatch.

## Evaluation steps
1. Prepare a CSV with `document` and `reference_summary` columns.
2. Keep documents and references paired; remove blank rows.
3. Run `python evaluate.py data/your_evaluation.csv`.
4. Report ROUGE-1, ROUGE-2 and ROUGE-L F1 averages, sample count and dataset details.
5. Have at least one human reviewer rate factual consistency, coverage, readability, conciseness and unsupported claims.

## Reporting template
| Metric | Result |
|---|---|
| Number of examples | Fill after running |
| ROUGE-1 F1 | Fill after running |
| ROUGE-2 F1 | Fill after running |
| ROUGE-L F1 | Fill after running |

No metric should be reported before running the evaluation script on a documented set.

## Test matrix
- Short and long documents
- PDF, DOCX and TXT inputs
- Pasted text
- Empty/unsupported/encrypted documents
- Malformed file contents and upload size boundary
- Short/medium/long summary options
- Structured/bullet/paragraph formats
- Account creation, duplicate signup and incorrect login
- Per-user document access and deletion
- PDF, DOCX and TXT export
