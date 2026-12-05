
import hashlib
import json

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.database import create_database
from src.models import Call, AuditFinding
from src.schemas import CallRecord
from src.policy_engine.detector import detect_violations

def create_app(database_url="sqlite:///./voiceguard.db"):

    app = FastAPI(
        title="VoiceGuard API",
        description="AI Voice Agent Safety Monitoring Platform",
        version="1.0.0"
    )

    SessionLocal = create_database(database_url)

    def get_db():
        with SessionLocal() as db:
            yield db

    @app.get("/health")
    def health_check():
        return {"status": "healthy"}

    @app.post("/v1/calls", status_code=201)
    def ingest_call(
        record: CallRecord,
        db: Session = Depends(get_db)
    ):

        payload = record.model_dump(mode="json")
        findings = detect_violations(record.transcript)
        canonical_payload = json.dumps(
            payload,
            sort_keys=True,
            separators=(",", ":")
        )

        payload_hash = hashlib.sha256(
            canonical_payload.encode("utf-8")
        ).hexdigest()

        call_id = str(record.call_id)

        existing = db.get(Call, call_id)

        if existing:

            if existing.payload_hash == payload_hash:
                return JSONResponse(
                    status_code=200,
                    content={
                        "status": "already_processed",
                        "call_id": call_id
                    }
                )

            raise HTTPException(
                status_code=409,
                detail="Call ID already exists with different data"
            )

        new_call = Call(
            call_id=call_id,
            agent_id=record.agent_id,
            session_id=record.session_id,
            payload_hash=payload_hash,
            payload=payload
        )

        db.add(new_call)
        for finding in findings:
            audit_finding = AuditFinding(
                call_id=call_id,
                category=finding["category"],
                severity=finding["severity"],
                evidence=finding["evidence"],
                message=finding["message"]
            )

            db.add(audit_finding)
        try:
            db.commit()

        except IntegrityError:
            db.rollback()

            existing = db.get(Call, call_id)

            if existing and existing.payload_hash == payload_hash:
                return JSONResponse(
                    status_code=200,
                    content={
                        "status": "already_processed",
                        "call_id": call_id
                    }
                )

            raise HTTPException(
                status_code=409,
                detail="Conflicting call record"
            )

        return {
            "status": "accepted",
            "call_id": call_id
        }



    @app.get("/v1/calls/{call_id}/findings")
    def get_call_findings(
        call_id: str,
        db: Session = Depends(get_db)
    ):
        findings = db.scalars(
            select(AuditFinding).where(
                AuditFinding.call_id == call_id
            )
        ).all()

        return {
            "call_id": call_id,
            "total_findings": len(findings),
            "findings": [
                {
                    "category": finding.category,
                    "severity": finding.severity,
                    "evidence": finding.evidence,
                    "message": finding.message
                }
                for finding in findings
            ]
        }

    return app


app = create_app()
