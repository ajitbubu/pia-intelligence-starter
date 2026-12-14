"""Run a complete synthetic flow in process without opening a listening socket."""
import os,secrets,json
from pathlib import Path
from fastapi.testclient import TestClient
from app.api.http import create_app

def main():
    os.environ.update(PIA_DEMO_MODE="true",PIA_DEMO_TOKEN_A=secrets.token_urlsafe(48),
                      PIA_DEMO_TOKEN_B=secrets.token_urlsafe(48))
    client=TestClient(create_app(),headers={"Authorization":"Bearer "+os.environ["PIA_DEMO_TOKEN_A"]})
    prefix="/v1/assessments/hr"; root=Path(__file__).resolve().parents[1]
    for file,source in (("hr_onboarding.txt","CURRENT"),("hr_historical.txt","HISTORICAL"),("hr_ropa.txt","ROPA")):
        r=client.post(prefix+"/evidence",json={"title":file,"source":source,"text":(root/"fixtures"/file).read_text()})
        r.raise_for_status()
    rev=client.get(prefix).json()["revision"]
    r=client.post(prefix+"/analyze",json={"expected_revision":rev});r.raise_for_status()
    items=r.json()
    enc=next(s for s in items if s["question_id"]=="q_encryption")
    reviewed=client.post(prefix+"/suggestions/"+enc["id"]+"/review",json={"action":"ACCEPT","expected_revision":1})
    reviewed.raise_for_status()
    print(json.dumps({"suggestions":items,"review":reviewed.json(),
                      "process_changes":client.get(prefix+"/process-changes").json(),
                      "mapping":client.get(prefix+"/template-mapping").json()},indent=2))
if __name__=="__main__": main()
