from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class DiagnosticInput(BaseModel):
    machine_name: str = Field(min_length=2, max_length=160)
    machine_type: str = Field(min_length=2, max_length=120)
    operator: str = Field(min_length=2, max_length=120)
    operating_hours: float = Field(ge=0, le=300000)
    voltage: float = Field(gt=0, le=20000)
    current: float = Field(gt=0, le=5000)
    power_kw: float = Field(gt=0, le=5000)
    temperature_c: float = Field(ge=-40, le=220)
    vibration_mm_s: float = Field(ge=0, le=80)
    insulation_mohm: float = Field(ge=0, le=10000)
    bearing_temp_c: float = Field(ge=-40, le=180)
    noise_db: float = Field(ge=0, le=140)
    speed_rpm: float = Field(gt=0, le=50000)
    load_percent: float = Field(ge=0, le=150)
    notes: str | None = Field(default=None, max_length=1000)


class ParameterAssessment(BaseModel):
    key: str
    label: str
    value: float
    unit: str
    status: Literal["normal", "warning", "critical"]
    message: str
    contribution: float
    normal_range: str = ""
    warning_range: str = ""
    deviation: str = ""
    severity_points: float = 0
    possible_causes: list[str] = Field(default_factory=list)
    control_actions: list[str] = Field(default_factory=list)


class DiagnosticMetric(BaseModel):
    label: str
    value: str
    unit: str = ""
    interpretation: str


class DiagnosticDetail(BaseModel):
    title: str
    description: str
    severity: Literal["info", "warning", "critical"] = "info"


class Recommendation(BaseModel):
    priority: Literal["high", "medium", "low"]
    text: str


class DiagnosticResult(BaseModel):
    score: float
    status: str
    risk_level: str
    conclusion: str
    assessments: list[ParameterAssessment]
    recommendations: list[Recommendation]
    summary: list[DiagnosticMetric] = Field(default_factory=list)
    diagnostic_details: list[DiagnosticDetail] = Field(default_factory=list)
    critical_factors: list[str] = Field(default_factory=list)
    maintenance_plan: list[str] = Field(default_factory=list)
    monitoring_plan: list[str] = Field(default_factory=list)
    methodology: str = ""


class DiagnosticReportOut(BaseModel):
    id: int
    machine_name: str
    machine_type: str
    operator: str
    created_at: datetime
    input_data: DiagnosticInput
    result: DiagnosticResult


class DiagnosticHistoryItem(BaseModel):
    id: int
    machine_name: str
    machine_type: str
    status: str
    score: float
    risk_level: str
    created_at: datetime
