"""Explicit synthetic demo launcher: loopback only, one worker, no request access logs."""
import os,secrets
import uvicorn
def main():
    a=secrets.token_urlsafe(48); b=secrets.token_urlsafe(48)
    os.environ.update(PIA_DEMO_MODE="true",PIA_DEMO_TOKEN_A=a,PIA_DEMO_TOKEN_B=b)
    print("Synthetic demo only; do not use customer data. Loopback http://127.0.0.1:8000",flush=True)
    print("Temporary tenant A token (local console only): "+a,flush=True)
    uvicorn.run("app.main:create_app",factory=True,host="127.0.0.1",port=8000,access_log=False,proxy_headers=False,workers=1)
if __name__=="__main__": main()
