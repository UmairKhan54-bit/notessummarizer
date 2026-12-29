"""Evaluate NoteWise on CSV or the official SciTLDR Abstract test split.

SciTLDR mode:
  python evaluate.py --scitldr-jsonl data/scitldr_abstract_test.jsonl

The official test records contain source sentence lists and multiple human
reference targets. This script computes ROUGE-1/2/L F1 against each target
and reports the best-reference score per example. This multi-reference policy
is explicitly reported because it is not directly comparable to single-
reference ROUGE results or every published SciTLDR baseline.
"""
import argparse
import csv
import json
from pathlib import Path

from rouge_score import rouge_scorer

from summarizer_core import summarize


METRICS = ("rouge1", "rouge2", "rougeL")


def score_pair(scorer, document: str, references: list[str]) -> dict[str, float]:
    generated, _, _ = summarize(document, "Long", "Paragraph")
    scores = [scorer.score(reference, generated) for reference in references if reference.strip()]
    if not scores:
        raise ValueError("Example has no non-empty reference summaries.")
    return {metric: max(item[metric].fmeasure for item in scores) for metric in METRICS}


def aggregate(rows: list[dict[str, float]]) -> dict[str, float]:
    if not rows:
        raise ValueError("No usable evaluation examples were found.")
    return {metric: sum(row[metric] for row in rows) / len(rows) for metric in METRICS} | {
        "examples": len(rows)
    }


def evaluate_csv(csv_path: Path, limit: int | None = None) -> dict[str, float]:
    scorer = rouge_scorer.RougeScorer(list(METRICS), use_stemmer=True)
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"document", "reference_summary"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must contain document and reference_summary columns.")
        for row in reader:
            document = (row.get("document") or "").strip()
            reference = (row.get("reference_summary") or "").strip()
            if document and reference:
                rows.append(score_pair(scorer, document, [reference]))
                if limit and len(rows) >= limit:
                    break
    return aggregate(rows)


def evaluate_scitldr(jsonl_path: Path, limit: int | None = None) -> dict[str, float]:
    scorer = rouge_scorer.RougeScorer(list(METRICS), use_stemmer=True)
    rows = []
    with jsonl_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            source = record.get("source", [])
            targets = record.get("target", [])
            document = " ".join(source) if isinstance(source, list) else str(source)
            references = targets if isinstance(targets, list) else [str(targets)]
            document = document.strip()
            references = [str(target).strip() for target in references if str(target).strip()]
            if not document or not references:
                continue
            rows.append(score_pair(scorer, document, references))
            if limit and len(rows) >= limit:
                break
    return aggregate(rows)


def main():
    parser = argparse.ArgumentParser(description="Evaluate NoteWise with ROUGE.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--scitldr-jsonl", type=Path)
    group.add_argument("--csv", type=Path)
    parser.add_argument("--limit", type=int, default=None, help="Optional first-N sample for quick checks.")
    parser.add_argument("--output", type=Path, default=Path("evaluation_results.json"))
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive.")
    is_scitldr = args.scitldr_jsonl is not None
    result = (evaluate_scitldr(args.scitldr_jsonl, args.limit) if is_scitldr
              else evaluate_csv(args.csv, args.limit))
    report = {
        "project": "NoteWise",
        "algorithm": "TF-IDF sentence centrality with cosine similarity",
        "dataset": "allenai/scitldr" if is_scitldr else "user-provided CSV",
        "configuration": "Abstract" if is_scitldr else None,
        "split": "test" if is_scitldr else "user-provided",
        "reference_policy": "maximum ROUGE F1 across human-written targets per example" if is_scitldr else "single human-written reference",
        "metrics": {key: round(value, 6) for key, value in result.items() if key != "examples"},
        "examples": int(result["examples"]),
        "caveat": "SciTLDR contains scientific abstracts and very short TLDR references; these scores do not establish performance on lecture notes. Multi-reference max scoring is not directly comparable to single-reference results."
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
