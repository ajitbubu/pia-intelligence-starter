"""Illustrative local model adapters; install approved lock and provide local weights."""
from pathlib import Path

def load_nli(path):
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    import torch
    path=Path(path).resolve(strict=True)
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
    model=AutoModelForSequenceClassification.from_pretrained(path,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
    labels={int(i):str(v).lower() for i,v in model.config.id2label.items()}
    if set(labels.values()) != {"entailment","contradiction","neutral"}:
        raise ValueError("explicit label manifest required")
    def classify(premise,hypothesis):
        if len(premise)>12000 or len(hypothesis)>1000: raise ValueError("too large")
        inputs=tok(premise,hypothesis,return_tensors="pt",truncation=False)
        if inputs["input_ids"].shape[1]>512: raise ValueError("chunk too long")
        with torch.inference_mode():
            probs=model(**inputs).logits.softmax(-1)[0].tolist()
        return {labels[i]:float(v) for i,v in enumerate(probs)}
    return classify

def extract_qa(path, question, context, no_answer_threshold):
    """One already-bounded chunk; SQuAD2-like model, validate threshold on holdout."""
    import torch
    from transformers import AutoTokenizer, AutoModelForQuestionAnswering
    path=Path(path).resolve(strict=True)
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False,use_fast=True)
    model=AutoModelForQuestionAnswering.from_pretrained(path,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
    enc=tok(question,context,return_offsets_mapping=True,return_tensors="pt",truncation=False)
    if enc["input_ids"].shape[1]>512: raise ValueError("rechunk input")
    seq=enc.sequence_ids(0)
    offsets=enc.pop("offset_mapping")[0].tolist()
    with torch.inference_mode():
        result=model(**enc)
    start=result.start_logits[0].tolist(); end=result.end_logits[0].tolist()
    cls=enc["input_ids"][0].tolist().index(tok.cls_token_id)
    candidates=[(start[i]+end[j],i,j) for i in range(len(seq)) if seq[i]==1
                for j in range(i,min(i+30,len(seq))) if seq[j]==1 and offsets[j][1]>offsets[i][0]]
    if not candidates: return None
    score,i,j=max(candidates)
    if score-start[cls]-end[cls] < no_answer_threshold: return None
    a,b=offsets[i][0],offsets[j][1]
    return {"text":context[a:b],"start":a,"end":b,"margin":score-start[cls]-end[cls]}

def embeddings(path, texts):
    from sentence_transformers import SentenceTransformer
    m=SentenceTransformer(str(Path(path).resolve(strict=True)),local_files_only=True,trust_remote_code=False)
    return m.encode(texts,normalize_embeddings=True)
