from app.domain import Question

# Curated, synthetic example. Clients cannot supply their own hypotheses/options.
CURRENT = (
    Question("q_encryption","ENC","Are employee records encrypted at rest?","BOOLEAN",("encryption",)),
    Question("q_categories","CAT","Which personal data categories are processed?","MULTI_CHOICE",("categories",),("IDENTITY","FINANCIAL","CONTACT")),
    Question("q_storage","STORAGE","What is the primary storage system?","SINGLE_CHOICE",("storage",),("HRMS","PAYROLL")),
    Question("q_retention","RET","What is the retention period and deletion mechanism?","FREE_TEXT",("retention","disposal")),
    Question("q_transfer","TRANSFER","Are records transferred internationally?","BOOLEAN",("transfer",)),
)
HISTORICAL = (
    Question("q_old_encryption","ENC","Are employee records encrypted at rest?","BOOLEAN",("encryption",)),
    Question("q_old_retention","RET","What is the retention period?","FREE_TEXT",("retention",)),
    Question("q_old_deprecated","OLD","Legacy question","BOOLEAN",("old",)),
)

def map_versions(old=HISTORICAL,new=CURRENT):
    old_by={q.control:q for q in old}
    new_by={q.control:q for q in new}
    results=[]
    for control,q in new_by.items():
        prev=old_by.get(control)
        status="NEW" if prev is None else (
            "EQUIVALENT" if (prev.prompt,prev.kind,prev.facets,prev.options)==
                             (q.prompt,q.kind,q.facets,q.options)
            else "PARTIAL")
        results.append({"control":control,"old_id":prev.id if prev else None,
                        "new_id":q.id,"mapping":status})
    results += [{"control":c,"old_id":q.id,"new_id":None,"mapping":"REMOVED"}
                for c,q in old_by.items() if c not in new_by]
    return results
