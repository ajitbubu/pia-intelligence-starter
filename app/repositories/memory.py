"""Thread-safe in-memory store; ephemeral synthetic pilot only."""
import threading,hashlib
from app.domain import Assessment, Evidence, new_id

class NotFound(Exception): pass
class Conflict(Exception): pass
class Limit(Exception): pass

class MemoryRepository:
    def __init__(self, principals):
        self.lock=threading.RLock()
        self.assessments={(p.tenant,a):Assessment(a,p.tenant,p.actor)
                          for p in principals for a in p.assigned}
        self.audit=[]
    def get(self,p,id_):
        a=self.assessments.get((p.tenant,id_))
        if not a or id_ not in p.assigned or a.owner!=p.actor: raise NotFound()
        return a
    def authorized_documents(self,p,a):
        return [d for d in a.evidence.values() if d.tenant==p.tenant and d.owner==p.actor and d.assessment_id==a.id]
    def add(self,p,a,body):
        if len(a.evidence)>=20: raise Limit()
        digest=hashlib.sha256(body.text.encode()).hexdigest()
        if any(d.digest==digest and d.source==body.source for d in a.evidence.values()): raise Conflict()
        d=Evidence(new_id(),p.tenant,a.id,p.actor,body.title,body.text,body.source,digest)
        a.evidence[d.id]=d
        self.invalidate(a)
        self.record(p,a,"EVIDENCE_ADDED")
        return d
    def invalidate(self,a):
        a.revision+=1
        a.suggestions.clear()
        a.review_reasons.clear()
    def record(self,p,a,event):
        self.audit.append({"tenant":p.tenant,"actor":p.actor,"assessment":a.id,"revision":a.revision,"event":event})
        if len(self.audit)>1000: self.audit.pop(0)
