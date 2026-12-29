"""Compare fine-tuned FLAN-T5 and TF-IDF on the held-out SciTLDR test set."""
import argparse,json
from pathlib import Path
import torch
from rouge_score import rouge_scorer
from transformers import AutoModelForSeq2SeqLM,AutoTokenizer
from summarizer_core import summarize
METRICS=("rouge1","rouge2","rougeL")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model-dir",default="models/notewise-flan-t5-small")
    p.add_argument("--test-jsonl",default="data/scitldr_abstract_test.jsonl")
    p.add_argument("--output",default="transformer_evaluation.json")
    p.add_argument("--limit",type=int,default=0)
    a=p.parse_args()
    rows=[json.loads(x) for x in Path(a.test_jsonl).read_text(encoding="utf-8").splitlines() if x.strip()]
    if a.limit: rows=rows[:a.limit]
    tok=AutoTokenizer.from_pretrained(a.model_dir); model=AutoModelForSeq2SeqLM.from_pretrained(a.model_dir)
    device="cuda" if torch.cuda.is_available() else "cpu"; model.to(device); model.eval()
    scorer=rouge_scorer.RougeScorer(list(METRICS),use_stemmer=True)
    totals={n:{k:0.0 for k in METRICS} for n in ("tfidf","transformer")}; count=0
    for i,row in enumerate(rows,1):
        source=" ".join(row.get("source",[])) if isinstance(row.get("source"),list) else str(row.get("source",""))
        refs=row.get("target",[]); refs=[refs] if isinstance(refs,str) else refs
        refs=[str(x).strip() for x in refs if str(x).strip()]
        if not source.strip() or not refs: continue
        baseline=summarize(source,"Long","Paragraph")[0]
        inputs=tok("summarize: "+source,return_tensors="pt",max_length=512,truncation=True).to(device)
        with torch.no_grad(): generated=model.generate(**inputs,max_new_tokens=96,num_beams=4,length_penalty=0.8,early_stopping=True)
        prediction=tok.decode(generated[0],skip_special_tokens=True)
        for name,hyp in (("tfidf",baseline),("transformer",prediction)):
            scores=[scorer.score(ref,hyp) for ref in refs]
            for metric in METRICS: totals[name][metric]+=max(s[metric].fmeasure for s in scores)
        count+=1
        if i%50==0: print(f"Evaluated {i}/{len(rows)}",flush=True)
    result={"dataset":"SciTLDR Abstract","split":"test","examples":count,
      "reference_policy":"maximum ROUGE F1 across human-written targets per example",
      "base_model":"google/flan-t5-small","fine_tuned_model":a.model_dir,
      "metrics":{n:{k:round(v/max(1,count),6) for k,v in vals.items()} for n,vals in totals.items()}}
    Path(a.output).write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
