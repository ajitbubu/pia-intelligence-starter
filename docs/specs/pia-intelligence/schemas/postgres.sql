-- Proposed starter migration. Deploy using non-owner app role and approved grants.
CREATE TABLE assessment (tenant_id uuid NOT NULL, id uuid NOT NULL, bu_id uuid NOT NULL,
 template_revision text NOT NULL, revision bigint NOT NULL DEFAULT 1, acl_epoch bigint NOT NULL DEFAULT 1,
 PRIMARY KEY(tenant_id,id));
CREATE TABLE evidence (tenant_id uuid NOT NULL,id uuid NOT NULL, assessment_id uuid NOT NULL,
 digest text NOT NULL, object_key text NOT NULL, source_version text NOT NULL,
 status text NOT NULL CHECK(status IN ('QUARANTINED','SCANNED','EXTRACTED','INDEXED','FAILED','TOMBSTONED','PURGED')),
 effective_at timestamptz, PRIMARY KEY(tenant_id,id),
 FOREIGN KEY(tenant_id,assessment_id) REFERENCES assessment(tenant_id,id));
CREATE TABLE evidence_grant (tenant_id uuid NOT NULL,evidence_id uuid NOT NULL,subject_id uuid NOT NULL,
 epoch bigint NOT NULL,expires_at timestamptz,revoked boolean NOT NULL DEFAULT false,
 PRIMARY KEY(tenant_id,evidence_id,subject_id),FOREIGN KEY(tenant_id,evidence_id) REFERENCES evidence(tenant_id,id));
CREATE TABLE chunk (tenant_id uuid NOT NULL,id uuid NOT NULL,evidence_id uuid NOT NULL,
 locator jsonb NOT NULL, content_hash text NOT NULL, index_version text NOT NULL,
 PRIMARY KEY(tenant_id,id), FOREIGN KEY(tenant_id,evidence_id) REFERENCES evidence(tenant_id,id));
CREATE TABLE analysis_job (tenant_id uuid NOT NULL,id uuid NOT NULL,assessment_id uuid NOT NULL,
 snapshot jsonb NOT NULL, request_hash text NOT NULL, idem_key text NOT NULL, actor_id uuid NOT NULL,
 status text NOT NULL, attempt int NOT NULL DEFAULT 0, PRIMARY KEY(tenant_id,id),
 UNIQUE(tenant_id,assessment_id,actor_id,idem_key),
 FOREIGN KEY(tenant_id,assessment_id) REFERENCES assessment(tenant_id,id));
CREATE TABLE suggestion (tenant_id uuid NOT NULL,id uuid NOT NULL,job_id uuid NOT NULL,
 question_id text NOT NULL,status text NOT NULL,answer jsonb,confidence double precision CHECK(confidence BETWEEN 0 AND 1),
 model_manifest jsonb NOT NULL, revision bigint NOT NULL DEFAULT 1,
 PRIMARY KEY(tenant_id,id), FOREIGN KEY(tenant_id,job_id) REFERENCES analysis_job(tenant_id,id));
CREATE TABLE citation (tenant_id uuid NOT NULL,suggestion_id uuid NOT NULL,chunk_id uuid NOT NULL,
 start_offset int NOT NULL CHECK(start_offset>=0),end_offset int NOT NULL CHECK(end_offset>start_offset),
 facet text NOT NULL,PRIMARY KEY(tenant_id,suggestion_id,chunk_id,start_offset,end_offset,facet),
 FOREIGN KEY(tenant_id,suggestion_id) REFERENCES suggestion(tenant_id,id),
 FOREIGN KEY(tenant_id,chunk_id) REFERENCES chunk(tenant_id,id));
CREATE TABLE review (tenant_id uuid NOT NULL,id uuid NOT NULL,suggestion_id uuid NOT NULL,actor_id uuid NOT NULL,
 action text NOT NULL CHECK(action IN ('ACCEPT','EDIT','REJECT')),reason_code text,expected_revision bigint NOT NULL,
 created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(tenant_id,id),
 UNIQUE(tenant_id,suggestion_id,expected_revision), FOREIGN KEY(tenant_id,suggestion_id) REFERENCES suggestion(tenant_id,id));
CREATE TABLE graph_node (tenant_id uuid NOT NULL,id uuid NOT NULL,node_type text NOT NULL,canonical_key text NOT NULL,
 PRIMARY KEY(tenant_id,id),UNIQUE(tenant_id,node_type,canonical_key));
CREATE TABLE graph_fact (tenant_id uuid NOT NULL,id uuid NOT NULL,assessment_id uuid NOT NULL,subject_id uuid NOT NULL,
 predicate text NOT NULL,object_id uuid,typed_value jsonb, scope jsonb NOT NULL,valid_from timestamptz,valid_to timestamptz,
 assertion_state text NOT NULL,PRIMARY KEY(tenant_id,id),
 FOREIGN KEY(tenant_id,assessment_id) REFERENCES assessment(tenant_id,id),
 FOREIGN KEY(tenant_id,subject_id) REFERENCES graph_node(tenant_id,id),
 FOREIGN KEY(tenant_id,object_id) REFERENCES graph_node(tenant_id,id));
CREATE TABLE fact_provenance (tenant_id uuid NOT NULL,fact_id uuid NOT NULL,chunk_id uuid NOT NULL,
 start_offset int NOT NULL CHECK(start_offset>=0),end_offset int NOT NULL CHECK(end_offset>start_offset),
 PRIMARY KEY(tenant_id,fact_id,chunk_id,start_offset,end_offset),
 FOREIGN KEY(tenant_id,fact_id) REFERENCES graph_fact(tenant_id,id),
 FOREIGN KEY(tenant_id,chunk_id) REFERENCES chunk(tenant_id,id));
CREATE TABLE outbox (tenant_id uuid NOT NULL,id uuid NOT NULL,aggregate_id uuid NOT NULL,event_type text NOT NULL,
 revision bigint NOT NULL,created_at timestamptz DEFAULT now(),processed_at timestamptz,PRIMARY KEY(tenant_id,id));
CREATE TABLE audit_event (tenant_id uuid NOT NULL,id uuid NOT NULL,actor_id uuid NOT NULL,target_id uuid NOT NULL,
 event_type text NOT NULL,reason_code text,trace_id uuid NOT NULL,created_at timestamptz DEFAULT now(),PRIMARY KEY(tenant_id,id));
-- Tenant isolation only: application must additionally enforce assignment/grants.
DO $$ DECLARE t text; BEGIN
 FOREACH t IN ARRAY ARRAY['assessment','evidence','evidence_grant','chunk','analysis_job','suggestion','citation','review','graph_node','graph_fact','fact_provenance','outbox','audit_event'] LOOP
  EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY',t);
  EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY',t);
  EXECUTE format('CREATE POLICY tenant_scope ON %I USING (tenant_id = nullif(current_setting(''app.tenant_id'',true),'''')::uuid) WITH CHECK (tenant_id = nullif(current_setting(''app.tenant_id'',true),'''')::uuid)',t);
 END LOOP;
END $$;
-- Runtime must SET LOCAL app.tenant_id via parameterized set_config after verification;
-- deny UPDATE/DELETE on audit_event to application role. No superuser runtime.
