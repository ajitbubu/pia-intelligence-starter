import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"examples"))
from engine import *
from firewall import Policy,payload,validated_output
from solr_retrieval import requests,rrf

class Core(unittest.TestCase):
    def setUp(self):
        self.p=Principal("a","u",frozenset({"hr"}))
    def s(self,text,tenant="a",epoch=1,grants=frozenset({"u"}),active=True):
        return Span(tenant,"hr","c",text,grants,epoch,active)
    def result(self,spans,facets=["retention"],kind="FREE_TEXT"):
        return suggest(self.p,"hr",1,spans,facets,kind)
    def test_supported(self):
        r=self.result([self.s("7 years after termination")])
        self.assertEqual(r["answer"],"7 years after termination")
        self.assertIsNone(r["confidence"]); self.assertTrue(r["requires_review"])
    def test_unknown_not_no(self):
        self.assertEqual(self.result([self.s("unrelated")],["encryption"],"BOOLEAN")["status"],"INSUFFICIENT")
    def test_negation(self):
        self.assertIs(self.result([self.s("not encrypted at rest")],["encryption"],"BOOLEAN")["answer"],False)
    def test_conflict(self):
        self.assertEqual(self.result([self.s("7 years after termination"),self.s("5 years after termination")])["status"],"CONFLICT")
    def test_partial(self):
        self.assertEqual(self.result([self.s("7 years after termination")],["retention","disposal"])["status"],"PARTIAL")
    def test_cross_tenant(self):
        self.assertEqual(self.result([self.s("7 years after termination","b")])["citations"],[])
    def test_revoked(self):
        for span in (self.s("7 years after termination",epoch=2),self.s("7 years after termination",grants=frozenset()),self.s("7 years after termination",active=False)):
            self.assertEqual(self.result([span])["status"],"INSUFFICIENT")
    def test_review(self):
        r=self.result([self.s("7 years after termination")])
        self.assertFalse(review(r,"ACCEPT",1,1,assigned=True,evidence_current=True)["submitted"])
        with self.assertRaises(ValueError): review(r,"ACCEPT",1,2,assigned=True,evidence_current=True)
        self.assertFalse(review(r,"REJECT",1,1,assigned=True,evidence_current=True)["draft_complete"])
        with self.assertRaises(PermissionError): review(r,"ACCEPT",1,1,assigned=False,evidence_current=True)
    def test_multiple_choice(self):
        r=self.result([self.s("government identifier and bank account details")],["identity","financial"],"MULTI_CHOICE")
        self.assertEqual(r["answer"],["identity","financial"])
    def test_history(self):
        a={"control":"C","intent":"retain","kind":"FREE_TEXT","options":[],"scope":"HR"}
        self.assertEqual(mapping(a,{**a,"intent":"retain and delete"}),"PARTIAL")
        self.assertEqual(compare_facts({"vendor":"v"},{}),{"vendor":"NOT_OBSERVED"})
    def test_solr_scopes(self):
        sparse,dense=requests("a",["e1"],"{!unsafe}",[0.1]*1024)
        self.assertEqual(sparse["fq"],dense["fq"]); self.assertNotIn("{!unsafe}",sparse["q"])
        with self.assertRaises(ValueError): requests("a",[], "q",[0.1]*1024)
        with self.assertRaises(ValueError): requests("a",["x OR *:*"],"q",[0.1]*1024)
        self.assertEqual(rrf(["a","b"],["b","c"])[0],"b")
    def test_firewall(self):
        facts={"retention_years":7,"trigger":"TERMINATION"}
        kw=dict(verified=True,conflict=False,authorized=True,classification="APPROVED_INTERNAL",scan=lambda _:True)
        self.assertIsNone(payload(Policy(),0,facts,**kw))
        p=Policy(True,"RETENTION_SUMMARY",1)
        self.assertIsNone(payload(p,2,facts,**kw))
        self.assertIsNone(payload(p,1,{**facts,"name":"CANARY"},**kw))
        self.assertIsNone(payload(p,1,facts,**{**kw,"scan":lambda _:False}))
        self.assertIsNone(payload(p,1,facts,**{**kw,"scan":lambda _:1/0}))
        self.assertIsNone(payload(p,1,facts,**{**kw,"conflict":True}))
        approved=payload(p,1,facts,**kw)
        self.assertIsNone(validated_output({"style":"CONCISE","order":["secret"]},approved,lambda _:True))
        self.assertEqual(validated_output({"style":"CONCISE","order":["retention_years","trigger"]},approved,lambda _:True),"7 years after termination")
if __name__=="__main__": unittest.main()
