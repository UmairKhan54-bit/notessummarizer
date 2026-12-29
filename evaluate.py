"""Evaluate NoteWise summaries against human-written references from a CSV.

CSV columns: document,reference_summary
Run: python evaluate.py data/evaluation_template.csv
Only use licensed/permitted source documents and human-written references.
"""
import argparse
import csv
from pathlib import Path

from rouge_score import rouge_scorer

from summarizer_core import summarize


def evaluate_file(csv_path: Path) -> dict[str, float]:
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=True)
    totals = {"rouge1": 0.0, "rouge2": 0.0, "rougeL": 0.0}
    count = 0
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"document", "reference_summary"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must contain document and reference_summary columns.")
        for row in reader:
            document = (row.get("document") or "").strip()
            reference = (row.get("reference_summary") or "").strip()
            if not document or not reference:
                continue
            generated, _, _ = summarize(document, "Long", "Paragraph")
            scores = scorer.score(reference, generated)
            for metric in totals:
                totals[metric] += scores[metric].fmeasure
            count += 1
    if count == 0:
        raise ValueError("No usable evaluation rows. Add documents and human-written reference summaries.")
    return {metric: value / count for metric, value in totals.items()} | {"examples": count}


def main():
    parser = argparse.ArgumentParser(description="Calculate ROUGE scores for NoteWise.")
    parser.add_argument("csv_file", type=Path, help="CSV with document and reference_summary columns")
    args = parser.parse_args()
    results = evaluate_file(args.csv_file)
    print(f"Evaluated examples: {int(results['examples'])}")
    for metric in ("rouge1", "rouge2", "rougeL"):
        print(f"{metric}: {results[metric]:.4f}")


if __name__ == "__main__":
    main()
