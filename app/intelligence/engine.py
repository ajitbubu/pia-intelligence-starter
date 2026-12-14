"""Bounded ML-first suggestion pipeline; no generative model dependency."""
from app.domain import Suggestion,new_id
from .extraction import extract
from .retrieval import rank

def evaluate(question, documents, revision):
    # Rank all bounded documents, then examine all for contradiction.
    # Never discard contradictions merely because they rank below top-K.
    ranked=rank(question.prompt,documents)
    facts=[f for doc,_ in ranked for f in extract(doc) if f.facet in question.facets]
    current={facet:[f for f in facts if f.facet==facet and f.citation.source=="CURRENT"]
             for facet in question.facets}
    historical={facet:[f for f in facts if f.facet==facet and f.citation.source!="CURRENT"]
                for facet in question.facets}
    missing=[facet for facet,fs in current.items() if not fs]
    conflicts=[]
    for facet,fs in current.items():
        cv={f.value for f in fs}
        hv={f.value for f in historical[facet]}
        if question.kind=="MULTI_CHOICE":
            # Historical options not documented now are not confirmed removals.
            continue
        if len(cv)>1 or (cv and hv and hv!=cv):
            conflicts.append(facet)
    status="CONFLICT" if conflicts else ("PARTIAL" if len(missing)<len(question.facets)
             else "INSUFFICIENT") if missing else "SUPPORTED"
    answer=None
    if status=="SUPPORTED":
        values={k:fs[0].value for k,fs in current.items()}
        if question.kind=="MULTI_CHOICE":
            # Only documented positive options; no inference of absence.
            answer=sorted({str(f.value) for fs in current.values() for f in fs})
        elif question.kind=="FREE_TEXT":
            answer="; ".join(str(values[k]) for k in question.facets)
        else:
            answer=values[question.facets[0]]
    return Suggestion(id=new_id(),question_id=question.id,status=status,answer=answer,
        missing=missing,conflicts=conflicts,citations=[f.citation for f in facts],
        unknown_options=[o for o in question.options if o not in (answer if isinstance(answer,list) else [])] if question.kind=="MULTI_CHOICE" else [],
        confidence=None,assessment_revision=revision)

def process_changes(documents):
    old={}; new={}
    for d in documents:
        if d.source not in ("CURRENT","HISTORICAL"): continue
        target=new if d.source=="CURRENT" else old
        for fact in extract(d):
            if fact.facet in ("storage","purpose","vendor","retention"):
                target.setdefault(fact.facet,{}).setdefault(str(fact.value),[]).append(fact.citation)
    changes=[]
    for key in sorted(old.keys()|new.keys()):
        before=old.get(key,{}); after=new.get(key,{})
        state=("CONFLICT" if len(before)>1 or len(after)>1 else
               "NOT_OBSERVED" if not after else "ADDED" if not before else
               "UNCHANGED" if before.keys()==after.keys() else "CHANGED")
        changes.append({"facet":key,"state":state,"previous":sorted(before),"current":sorted(after),
            "citations":[c.model_dump() for d in (before,after) for cs in d.values() for c in cs]})
    return changes
