from app.intelligence.templates import CURRENT
from app.intelligence.engine import evaluate
from app.repositories.memory import Conflict,NotFound

def analyze(repo,p,a,expected):
    if a.revision!=expected: raise Conflict()
    # Do not overwrite reviewed drafts silently.
    if any(s.review_state!="PENDING" for s in a.suggestions.values()): raise Conflict()
    if a.suggestions: return list(a.suggestions.values())
    docs=repo.authorized_documents(p,a)
    results=[evaluate(q,docs,a.revision) for q in CURRENT]
    a.suggestions={s.id:s for s in results}
    repo.record(p,a,"ANALYZED")
    return results

def review(repo,p,a,id_,body):
    s=a.suggestions.get(id_)
    if not s: raise NotFound()
    if s.revision!=body.expected_revision or s.assessment_revision!=a.revision or s.review_state!="PENDING":
        raise Conflict()
    q=next(q for q in CURRENT if q.id==s.question_id)
    if body.action=="ACCEPT":
        if s.status!="SUPPORTED" or s.answer is None or body.edited_answer is not None: raise Conflict()
        if s.unknown_options and not (body.reason and body.reason.strip()): raise Conflict()
        state="ACCEPTED"; value=s.answer
    elif body.action=="REJECT":
        if body.edited_answer is not None: raise Conflict()
        state="REJECTED"; value=None
    else:
        value=body.edited_answer
        if not body.reason or not body.reason.strip(): raise Conflict()
        # Manual edits are recorded as manual, never marked evidence-supported.
        valid=(type(value) is bool if q.kind=="BOOLEAN" else
               isinstance(value,str) and value in q.options if q.kind=="SINGLE_CHOICE" else
               isinstance(value,list) and 0<len(value)<=len(q.options) and len(set(value))==len(value)
               and all(v in q.options for v in value) if q.kind=="MULTI_CHOICE" else
               isinstance(value,str) and 0<len(value.strip())<=1000)
        if not valid: raise Conflict()
        state="EDITED"
    updated=s.model_copy(update={"review_state":state,"reviewed_answer":value,"revision":s.revision+1})
    a.suggestions[id_]=updated
    if body.reason: a.review_reasons[id_]=body.reason
    repo.record(p,a,"REVIEW_"+state)
    return updated
