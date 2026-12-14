"""FastAPI route illustration. Fail closed until production auth/repository are injected.
No raw data, fake bearer tokens, or client-supplied tenant/roles."""
from typing import Annotated, Literal, Protocol
from uuid import UUID
from fastapi import FastAPI, Depends, HTTPException, Header
from pydantic import BaseModel, ConfigDict, Field

class Actor(BaseModel):
    model_config=ConfigDict(extra="forbid")
    subject: UUID
    tenant: UUID
    scopes: frozenset[str]

class AnalysisRequest(BaseModel):
    model_config=ConfigDict(extra="forbid", strict=True)
    template_revision: str=Field(min_length=1,max_length=100)
    assessment_revision: int=Field(ge=1)
    evidence_ids: list[Annotated[UUID, Field(strict=False)]]=Field(max_length=100)

class JobResponse(BaseModel):
    job_id: UUID

class Repository(Protocol):
    async def enqueue_authorized(self, actor: Actor, assessment_id: UUID,
        request: AnalysisRequest, idempotency_key: str) -> UUID: ...

async def verified_actor() -> Actor:
    # Replace dependency only with production OIDC validation plus role lookup.
    raise HTTPException(status_code=503,detail="Authentication not configured")

async def repository() -> Repository:
    # Implement atomic authorization, revision, idempotency, job/outbox in transaction.
    raise HTTPException(status_code=503,detail="Repository not configured")

app=FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
@app.post("/v1/assessments/{assessment_id}/analysis",response_model=JobResponse,status_code=202)
async def analyze(assessment_id: UUID, request: AnalysisRequest,
    actor: Annotated[Actor,Depends(verified_actor)],
    repo: Annotated[Repository,Depends(repository)],
    idem: Annotated[str, Header(alias="Idempotency-Key",min_length=1,max_length=100)]):
    if "pia:analyze" not in actor.scopes:
        raise HTTPException(status_code=403,detail="Operation prohibited")
    # Repository must verify ownership, every evidence grant and snapshot atomically.
    try:
        job=await repo.enqueue_authorized(actor,assessment_id,request,idem)
    except PermissionError:
        raise HTTPException(status_code=404,detail="Not found") from None
    return JobResponse(job_id=job)
