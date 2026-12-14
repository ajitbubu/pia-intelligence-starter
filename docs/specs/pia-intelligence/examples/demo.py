import json
from engine import Principal, Span, suggest, review, compare_facts
p=Principal("tenant-demo","bu-demo",frozenset({"hr"}))
spans=[Span("tenant-demo","hr","s1","Personnel records are retained for 7 years after termination. Secure deletion is required.",frozenset({"bu-demo"}),1),
       Span("other","hr","s2","5 years after termination",frozenset({"bu-demo"}),1)]
result=suggest(p,"hr",1,spans,["retention","disposal"],"FREE_TEXT")
print(json.dumps({"suggestion":result,"review":review(result,"ACCEPT",1,1,assigned=True,evidence_current=True),
                  "process_diff":compare_facts({"system":"HRMS","vendor":"old"},{"system":"new HRMS"})},indent=2))
