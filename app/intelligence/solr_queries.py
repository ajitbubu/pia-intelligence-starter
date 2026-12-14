"""Construct fixed search requests; call through authenticated internal client.
Canonical grant IDs come from authorization service, never request data."""
import re, math
ID=re.compile(r"[A-Za-z0-9_-]{1,80}\Z")
def requests(tenant, allowed_ids, query, vector):
    if not ID.fullmatch(tenant) or not 1<=len(allowed_ids)<=500 or any(not ID.fullmatch(x) for x in allowed_ids):
        raise ValueError("invalid scope; empty means no search")
    if not 1<=len(query)<=1000 or len(vector)!=1024 or any(not math.isfinite(x) for x in vector):
        raise ValueError("invalid query")
    # IDs allowlisted; tenant and authorized evidence filter in both paths.
    fq=[f"tenant_id:{tenant}", "evidence_id:("+" OR ".join(allowed_ids)+")","active:true"]
    # field parser treats user text as field value rather than arbitrary query syntax
    sparse={"q":"{!field f=content v=$user_text}","user_text":query,"fq":fq,"rows":20,"fl":"id,score"}
    dense={"q":"{!knn f=embedding topK=20}"+str([float(x) for x in vector]),"fq":fq,"rows":20,"fl":"id,score"}
    return sparse,dense
def rrf(*rankings):
    result={}
    for ranking in rankings:
        for i,id_ in enumerate(dict.fromkeys(ranking),1):
            result[id_]=result.get(id_,0)+1/(60+i)
    return sorted(result,key=lambda k:(-result[k],k))
