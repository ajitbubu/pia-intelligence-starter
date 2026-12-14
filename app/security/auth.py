"""Synthetic local demo only: random per-run bearer tokens, no production SSO."""
import os,hmac,re
from app.domain import Principal

TOKEN_RE=re.compile(r"[A-Za-z0-9_-]{43,128}")

def demo_credentials():
    if os.environ.get("PIA_DEMO_MODE")!="true":
        raise RuntimeError("Demo disabled: production identity integration required")
    a=os.environ.get("PIA_DEMO_TOKEN_A","")
    b=os.environ.get("PIA_DEMO_TOKEN_B","")
    if not TOKEN_RE.fullmatch(a) or not TOKEN_RE.fullmatch(b) or hmac.compare_digest(a,b):
        raise RuntimeError("Configure distinct high-entropy demo tokens")
    return ((a,Principal("tenant-a","bu-a",frozenset({"hr"}))),
            (b,Principal("tenant-b","bu-b",frozenset({"hr"}))))

def authenticate(authorization, credentials):
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token=authorization[7:]
    if not TOKEN_RE.fullmatch(token): return None
    for value,principal in credentials:
        if hmac.compare_digest(token,value): return principal
    return None
