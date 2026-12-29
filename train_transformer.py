"""Fine-tune FLAN-T5-small on official SciTLDR Abstract train/dev splits."""
import argparse, json, os, random, urllib.request
from pathlib import Path
import numpy as np
import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, DataCollatorForSeq2Seq, Seq2SeqTrainer, Seq2SeqTrainingArguments, set_seed
BASE="https://raw.githubusercontent.com/allenai/scitldr/master/SciTLDR-Data/SciTLDR-A/"
MODEL=os.getenv("MODEL_CHECKPOINT","google/flan-t5-small")
def download(name,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        req=urllib.request.Request(BASE+name+".jsonl",headers={"User-Agent":"NoteWise-Training/1.0"})
        with urllib.request.urlopen(req,timeout=90) as response: path.write_bytes(response.read())
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
def pairs(rows):
    out=[]
    for row in rows:
        source=" ".join(row.get("source",[])).strip()
        targets=row.get("target",[])
        if isinstance(targets,str): targets=[targets]
        for target in targets:
            if source and str(target).strip(): out.append({"source":"summarize: "+source,"target":str(target).strip()})
    return out
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir",default="models/notewise-flan-t5-small")
    p.add_argument("--epochs",type=float,default=2)
    p.add_argument("--max-train-samples",type=int,default=0)
    a=p.parse_args()
    set_seed(42); random.seed(42); np.random.seed(42)
    data=Path("data/scitldr_training")
    train=pairs(download("train",data/"train.jsonl")); valid=pairs(download("dev",data/"dev.jsonl"))
    if a.max_train_samples: train=train[:a.max_train_samples]
    print(f"Training pairs: {len(train)}; validation pairs: {len(valid)}; model: {MODEL}",flush=True)
    tokenizer=AutoTokenizer.from_pretrained(MODEL)
    model=AutoModelForSeq2SeqLM.from_pretrained(MODEL)
    def encode(batch):
        x=tokenizer(batch["source"],max_length=512,truncation=True)
        y=tokenizer(text_target=batch["target"],max_length=96,truncation=True)
        x["labels"]=y["input_ids"]; return x
    from datasets import Dataset
    train_ds=Dataset.from_list(train).map(encode,batched=True,remove_columns=["source","target"])
    valid_ds=Dataset.from_list(valid).map(encode,batched=True,remove_columns=["source","target"])
    args=Seq2SeqTrainingArguments(output_dir="training_checkpoints",num_train_epochs=a.epochs,
        per_device_train_batch_size=2,per_device_eval_batch_size=2,gradient_accumulation_steps=4,
        learning_rate=3e-4,warmup_ratio=0.05,weight_decay=0.01,logging_steps=25,
        evaluation_strategy="epoch",save_strategy="epoch",save_total_limit=1,load_best_model_at_end=True,
        metric_for_best_model="eval_loss",greater_is_better=False,predict_with_generate=False,
        fp16=torch.cuda.is_available(),report_to="none",dataloader_num_workers=0)
    trainer=Seq2SeqTrainer(model=model,args=args,train_dataset=train_ds,eval_dataset=valid_ds,
        tokenizer=tokenizer,data_collator=DataCollatorForSeq2Seq(tokenizer,model=model))
    trainer.train()
    out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True)
    trainer.save_model(str(out)); tokenizer.save_pretrained(str(out))
    meta={"base_model":MODEL,"dataset":"SciTLDR Abstract","train_documents":1992,
      "training_pairs":len(train),"validation_pairs":len(valid),"epochs":a.epochs,"seed":42,
      "max_input_tokens":512,"max_target_tokens":96}
    (out/"training_metadata.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    print("TRAINING_COMPLETE "+json.dumps(meta),flush=True)
if __name__=="__main__": main()
