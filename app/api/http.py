from fastapi import FastAPI, Depends, HTTPException, Header, Request
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse
from typing import Annotated
from app.domain import (Id,EvidenceInput,AnalysisInput,ReviewInput,Suggestion,Principal)
from app.security.auth import demo_credentials,authenticate
from app.repositories.memory import MemoryRepository,NotFound,Conflict,Limit
from app.orchestration.service import analyze,review
from app.intelligence.templates import CURRENT,map_versions
from app.intelligence.engine import process_changes

class BodyLimit:
    def __init__(self,app,max_bytes=65536):
        self.app=app; self.max_bytes=max_bytes
    async def __call__(self,scope,receive,send):
        if scope["type"]!="http" or scope["method"] not in ("POST","PUT","PATCH"):
            return await self.app(scope,receive,send)
        size=0; chunks=[]
        while True:
            event=await receive()
            if event["type"]=="http.disconnect": return
            if event["type"]!="http.request": continue
            data=event.get("body",b""); size+=len(data)
            if size>self.max_bytes:
                return await JSONResponse({"detail":"Request too large"},413)(scope,receive,send)
            chunks.append(data)
            if not event.get("more_body",False): break
        body=b"".join(chunks)
        sent=False
        async def replay():
            nonlocal sent
            if not sent:
                sent=True; return {"type":"http.request","body":body,"more_body":False}
            return await receive()
        return await self.app(scope,replay,send)

def create_app():
    credentials=demo_credentials()
    repo=MemoryRepository([p for _,p in credentials])
    app=FastAPI(title="Data Safeguard PIA starter (synthetic local only)",version="0.1.0",
                docs_url=None,redoc_url=None,openapi_url=None,debug=False)
    app.add_middleware(BodyLimit)
    @app.exception_handler(RequestValidationError)
    async def validation_error(request,exc):
        return JSONResponse({"detail":"Invalid request"},422)
    @app.exception_handler(NotFound)
    async def not_found(request,exc):
        return JSONResponse({"detail":"Not found"},404)
    @app.exception_handler(Conflict)
    async def conflict_error(request,exc):
        return JSONResponse({"detail":"Stale revision, duplicate or invalid review"},409)
    @app.exception_handler(Limit)
    async def limit_error(request,exc):
        return JSONResponse({"detail":"Demo capacity exceeded"},429)

    def principal(authorization: Annotated[str|None,Header()]=None):
        p=authenticate(authorization,credentials)
        if p is None: raise HTTPException(401,"Authentication required")
        return p
    Actor=Annotated[Principal,Depends(principal)]
    @app.get("/health")
    def health(): return {"status":"ok","mode":"ML_ONLY","demo":True}
    @app.get("/v1/assessments/{assessment_id}")
    def assessment(assessment_id: Id,p: Actor):
        with repo.lock:
            a=repo.get(p,assessment_id)
            return {"id":a.id,"revision":a.revision,"template_version":"hr-3",
                    "questions":[{"id":q.id,"text":q.prompt,"kind":q.kind,"options":q.options} for q in CURRENT]}
    @app.post("/v1/assessments/{assessment_id}/evidence",status_code=201)
    def evidence(assessment_id: Id,body: EvidenceInput,p: Actor):
        if not body.text.strip() or "\x00" in body.text: raise HTTPException(422,"Invalid text")
        with repo.lock:
            a=repo.get(p,assessment_id); d=repo.add(p,a,body)
            return {"id":d.id,"assessment_revision":a.revision}
    @app.get("/v1/assessments/{assessment_id}/evidence/{evidence_id}")
    def get_evidence(assessment_id: Id,evidence_id: Id,p: Actor):
        with repo.lock:
            a=repo.get(p,assessment_id)
            d=next((e for e in repo.authorized_documents(p,a) if e.id==evidence_id),None)
            if d is None: raise NotFound()
            return {"id":d.id,"title":d.title,"text":d.text,"source":d.source,"digest":d.digest}
    @app.delete("/v1/assessments/{assessment_id}/evidence/{evidence_id}")
    def delete_evidence(assessment_id: Id,evidence_id: Id,p: Actor):
        with repo.lock:
            a=repo.get(p,assessment_id)
            if evidence_id not in {d.id for d in repo.authorized_documents(p,a)}: raise NotFound()
            del a.evidence[evidence_id]; repo.invalidate(a); repo.record(p,a,"EVIDENCE_DELETED")
            return {"assessment_revision":a.revision}
    @app.post("/v1/assessments/{assessment_id}/analyze",response_model=list[Suggestion])
    def analysis(assessment_id: Id,body: AnalysisInput,p: Actor):
        with repo.lock:
            a=repo.get(p,assessment_id); return analyze(repo,p,a,body.expected_revision)
    @app.get("/v1/assessments/{assessment_id}/suggestions",response_model=list[Suggestion])
    def suggestions(assessment_id: Id,p: Actor):
        with repo.lock: return list(repo.get(p,assessment_id).suggestions.values())
    @app.post("/v1/assessments/{assessment_id}/suggestions/{suggestion_id}/review",response_model=Suggestion)
    def review_answer(assessment_id: Id,suggestion_id: Id,body: ReviewInput,p: Actor):
        with repo.lock:
            a=repo.get(p,assessment_id); return review(repo,p,a,suggestion_id,body)
    @app.get("/v1/assessments/{assessment_id}/process-changes")
    def changes(assessment_id: Id,p: Actor):
        with repo.lock:
            a=repo.get(p,assessment_id); return process_changes(repo.authorized_documents(p,a))
    @app.get("/v1/assessments/{assessment_id}/template-mapping")
    def mapping(assessment_id: Id,p: Actor):
        with repo.lock:
            repo.get(p,assessment_id); return map_versions()
    return app
