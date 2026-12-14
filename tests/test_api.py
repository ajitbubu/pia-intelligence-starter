import os,secrets,unittest
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from app.api.http import create_app
from app.optional_llm.router import synthesize, LLMDisabled
from app.privacy_firewall.gate import Policy, payload, validated_output
from app.intelligence.solr_queries import requests as solr_requests

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.a,self.b=secrets.token_urlsafe(48),secrets.token_urlsafe(48)
        with patch.dict(os.environ,{"PIA_DEMO_MODE":"true","PIA_DEMO_TOKEN_A":self.a,"PIA_DEMO_TOKEN_B":self.b}):
            self.client=TestClient(create_app())
        self.h={"Authorization":"Bearer "+self.a}; self.hb={"Authorization":"Bearer "+self.b}
        self.base="/v1/assessments/hr"
    def add(self,text,source="CURRENT",headers=None):
        return self.client.post(self.base+"/evidence",headers=headers or self.h,json={"title":"synthetic","source":source,"text":text})
    def analyze(self):
        rev=self.client.get(self.base,headers=self.h).json()["revision"]
        r=self.client.post(self.base+"/analyze",headers=self.h,json={"expected_revision":rev})
        self.assertEqual(r.status_code,200,r.text)
        return {s["question_id"]:s for s in r.json()}
    def review(self,s,action="ACCEPT",extra=None,headers=None):
        return self.client.post(self.base+"/suggestions/"+s["id"]+"/review",headers=headers or self.h,
            json={"action":action,"expected_revision":s["revision"],**(extra or {})})
    def test_auth_and_missing_assignment(self):
        self.assertEqual(self.client.get(self.base).status_code,401)
        self.assertEqual(self.client.get("/v1/assessments/unknown",headers=self.h).status_code,404)
    def test_cross_tenant_evidence(self):
        id_=self.add("Employee records are encrypted at rest.").json()["id"]
        url=self.base+"/evidence/"+id_
        self.assertEqual(self.client.get(url,headers=self.h).status_code,200)
        self.assertEqual(self.client.get(url,headers=self.hb).status_code,404)
        self.assertEqual(self.client.delete(url,headers=self.hb).status_code,404)
        s=self.analyze()["q_encryption"]
        self.assertEqual(self.review(s,headers=self.hb).status_code,404)
    def test_unknown_not_no(self):
        r=self.analyze()["q_transfer"]
        self.assertEqual(r["status"],"INSUFFICIENT"); self.assertIsNone(r["answer"])
    def test_explicit_negative(self):
        self.add("Employee records are not encrypted at rest.")
        self.assertIs(self.analyze()["q_encryption"]["answer"],False)
    def test_not_conditional(self):
        self.add("If approved, Employee records are encrypted at rest.")
        self.assertEqual(self.analyze()["q_encryption"]["status"],"INSUFFICIENT")
    def test_historical_only_not_current(self):
        self.add("Employee records are encrypted at rest.","HISTORICAL")
        self.assertEqual(self.analyze()["q_encryption"]["status"],"INSUFFICIENT")
    def test_conflict_and_manual_edit(self):
        self.add("Employee records are retained for 7 years after termination.\nEmployee records are disposed of by secure deletion.")
        self.add("Employee records are retained for 5 years after termination.","HISTORICAL")
        s=self.analyze()["q_retention"]
        self.assertEqual(s["status"],"CONFLICT");self.assertEqual(self.review(s).status_code,409)
        self.assertEqual(self.review(s,"EDIT",{"edited_answer":"manual"}).status_code,409)
        r=self.review(s,"EDIT",{"edited_answer":"7 years; deletion","reason":"manual source review"})
        self.assertEqual(r.status_code,200);self.assertEqual(r.json()["status"],"CONFLICT")
    def test_partial(self):
        self.add("Employee records are retained for 7 years after termination.")
        s=self.analyze()["q_retention"]
        self.assertEqual(s["status"],"PARTIAL");self.assertEqual(s["missing"],["disposal"])
    def test_citation_offsets_review(self):
        txt="Unrelated\nEmployee records are encrypted at rest.\n"
        id_=self.add(txt).json()["id"]
        r=self.analyze()["q_encryption"]; c=r["citations"][0]
        self.assertEqual(txt[c["start"]:c["end"]],"Employee records are encrypted at rest.")
        self.assertEqual(c["evidence_id"],id_);self.assertIsNone(r["confidence"])
        self.assertEqual(self.review(r).json()["review_state"],"ACCEPTED")
        self.assertEqual(self.review(r).status_code,409)
    def test_multichoice_unknown(self):
        self.add("Employee data category: IDENTITY.")
        s=self.analyze()["q_categories"]
        self.assertEqual(s["answer"],["IDENTITY"]);self.assertEqual(s["unknown_options"],["FINANCIAL","CONTACT"])
        self.assertEqual(self.review(s).status_code,409)
        self.assertEqual(self.review(s,extra={"reason":"verified manual category scope"}).status_code,200)
    def test_single_choice(self):
        self.add("Primary employee record system: HRMS.")
        self.assertEqual(self.analyze()["q_storage"]["answer"],"HRMS")
    def test_delete_invalidates(self):
        d=self.add("Employee records are encrypted at rest.").json()["id"]
        s=self.analyze()["q_encryption"]
        self.assertEqual(self.client.delete(self.base+"/evidence/"+d,headers=self.h).status_code,200)
        self.assertEqual(self.review(s).status_code,404)
        self.assertEqual(self.analyze()["q_encryption"]["status"],"INSUFFICIENT")
    def test_stale_analysis(self):
        self.add("Employee records are encrypted at rest.")
        self.assertEqual(self.client.post(self.base+"/analyze",headers=self.h,json={"expected_revision":1}).status_code,409)
    def test_reject(self):
        s=self.analyze()["q_transfer"]
        r=self.review(s,"REJECT");self.assertEqual(r.json()["review_state"],"REJECTED")
        self.assertIsNone(r.json()["reviewed_answer"])
    def test_process_change(self):
        self.add("Primary employee record system: PAYROLL.\nProcessing vendor: Internal HR.","HISTORICAL")
        self.add("Primary employee record system: HRMS.")
        result={c["facet"]:c["state"] for c in self.client.get(self.base+"/process-changes",headers=self.h).json()}
        self.assertEqual(result,{"storage":"CHANGED","vendor":"NOT_OBSERVED"})
    def test_mapping(self):
        r={m["control"]:m["mapping"] for m in self.client.get(self.base+"/template-mapping",headers=self.h).json()}
        self.assertEqual(r["RET"],"PARTIAL");self.assertEqual(r["OLD"],"REMOVED")
    def test_body_limit_and_no_echo(self):
        r=self.add("x"*70000);self.assertEqual(r.status_code,413)
        r=self.client.post(self.base+"/evidence",headers=self.h,json={"text":"CANARY_SECRET","extra":"x"})
        self.assertEqual(r.status_code,422);self.assertNotIn("CANARY_SECRET",r.text)
    def test_extra_tenant_rejected(self):
        r=self.client.post(self.base+"/evidence",headers=self.h,json={"title":"s","text":"hello","tenant":"tenant-b"})
        self.assertEqual(r.status_code,422)
    def test_duplicate(self):
        self.add("test");self.assertEqual(self.add("test").status_code,409)
    def test_default_llm_disabled(self):
        with self.assertRaises(LLMDisabled): synthesize()
        with patch.dict(os.environ,{"PIA_DEMO_MODE":"false"}):
            with self.assertRaises(RuntimeError): create_app()
    def test_firewall(self):
        facts={"retention_years":7,"trigger":"TERMINATION"}
        kwargs=dict(verified=True,conflict=False,authorized=True,classification="APPROVED_INTERNAL",scan=lambda _:True)
        self.assertIsNone(payload(Policy(),0,facts,**kwargs))
        p=Policy(True,"RETENTION_SUMMARY",1)
        self.assertIsNone(payload(p,1,{**facts,"pii":"CANARY"},**kwargs))
        self.assertIsNone(payload(p,1,facts,**{**kwargs,"scan":lambda _:1/0}))
        approved=payload(p,1,facts,**kwargs)
        self.assertIsNone(validated_output({"style":"CONCISE","order":["secret"]},approved,lambda _:True))
    def test_solr_retrieval_scope(self):
        a,b=solr_requests("tenant-a",["doc1"],"{!malicious}",[0.1]*1024)
        self.assertEqual(a["fq"],b["fq"]);self.assertNotIn("{!malicious}",a["q"])
        with self.assertRaises(ValueError): solr_requests("tenant-a",["*:*"],"query",[0.1]*1024)

if __name__=="__main__": unittest.main()
