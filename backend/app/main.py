from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import Base, engine, get_db
from app.diagnostics import run_diagnostics
from app.models import DiagnosticReport
from app.schemas import DiagnosticHistoryItem, DiagnosticInput, DiagnosticReportOut

settings = get_settings()

app = FastAPI(
    title="EMDiag API",
    description="API диагностики технического состояния электронной машины по рабочим параметрам.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/diagnostics", response_model=DiagnosticReportOut)
def create_diagnostic_report(payload: DiagnosticInput, db: Session = Depends(get_db)) -> DiagnosticReportOut:
    result = run_diagnostics(payload)
    payload_data = payload.model_dump()
    result_data = result.model_dump()

    report = DiagnosticReport(
        machine_name=payload.machine_name,
        machine_type=payload.machine_type,
        status=result.status,
        score=result.score,
        risk_level=result.risk_level,
        input_data=payload_data,
        result_data=result_data,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return _to_report_out(report)


@app.get("/api/reports", response_model=list[DiagnosticHistoryItem])
def list_reports(db: Session = Depends(get_db)) -> list[DiagnosticHistoryItem]:
    reports = db.scalars(select(DiagnosticReport).order_by(DiagnosticReport.created_at.desc()).limit(20)).all()
    return [
        DiagnosticHistoryItem(
            id=report.id,
            machine_name=report.machine_name,
            machine_type=report.machine_type,
            status=report.status,
            score=report.score,
            risk_level=report.risk_level,
            created_at=report.created_at,
        )
        for report in reports
    ]


@app.get("/api/reports/{report_id}", response_model=DiagnosticReportOut)
def get_report(report_id: int, db: Session = Depends(get_db)) -> DiagnosticReportOut:
    report = db.get(DiagnosticReport, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Отчет не найден")
    return _to_report_out(report)


def _to_report_out(report: DiagnosticReport) -> DiagnosticReportOut:
    input_data = DiagnosticInput(**report.input_data)
    return DiagnosticReportOut(
        id=report.id,
        machine_name=report.machine_name,
        machine_type=report.machine_type,
        operator=input_data.operator,
        created_at=report.created_at,
        input_data=input_data,
        result=report.result_data,
    )
