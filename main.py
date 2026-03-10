import asyncio
import uuid
import logging
import time
from typing import List, Dict, Optional
from pydantic import BaseModel, Field, validator
from fastapi import FastAPI, HTTPException, BackgroundTasks

# --- Configuration & Logging ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("VigorStream")

# --- Domain Models ---
class PatientVitals(BaseModel):
    patient_id: str
    heart_rate: float = Field(..., gt=0, lt=300)
    spO2: float = Field(..., ge=0, le=100)
    systolic: float
    diastolic: float
    timestamp: float = Field(default_factory=time.time)

    @validator('spO2')
    def check_hypoxia(cls, v):
        if v < 90:
            logger.warning("ALARM: Low oxygen saturation detected!")
        return v

class TriageAlert(BaseModel):
    alert_id: str
    patient_id: str
    severity: str
    reason: str
    timestamp: float

# --- Core Engine: The Sentinel ---
class SentinelEngine:
    """Architectural Component: Handles real-time anomaly detection logic."""
    
    @staticmethod
    async def analyze_vitals(vitals: PatientVitals) -> Optional[TriageAlert]:
        # Simulated complex analysis (ML Inference could plug in here)
        reasons = []
        if vitals.heart_rate > 120 or vitals.heart_rate < 50:
            reasons.append(f"Abnormal Heart Rate: {vitals.heart_rate}")
        if vitals.spO2 < 92:
            reasons.append(f"Hypoxia Risk: {vitals.spO2}%")
        if vitals.systolic > 180:
            reasons.append(f"Hypertensive Crisis: {vitals.systolic}")

        if reasons:
            return TriageAlert(
                alert_id=str(uuid.uuid4()),
                patient_id=vitals.patient_id,
                severity="CRITICAL" if vitals.spO2 < 88 else "WARNING",
                reason="; ".join(reasons),
                timestamp=time.time()
            )
        return None

# --- API Layer ---
app = FastAPI(title="VigorStream Sentinel Gateway")

# In-memory store for demo purposes (In production, use Redis/TimescaleDB)
alert_history: List[TriageAlert] = []

async def process_telemetry(vitals: PatientVitals):
    """Background task for non-blocking analysis."""
    alert = await SentinelEngine.analyze_vitals(vitals)
    if alert:
        alert_history.append(alert)
        logger.error(f"PATIENT ALERT [{vitals.patient_id}]: {alert.reason}")
        # Here you would trigger WebSockets or Push Notifications

@app.post("/ingest", status_code=202)
async def ingest_vitals(vitals: PatientVitals, background_tasks: BackgroundTasks):
    """
    High-availability endpoint for medical device telemetry.
    Returns 202 Accepted to minimize latency for edge devices.
    """
    background_tasks.add_task(process_telemetry, vitals)
    return {"status": "received", "patient_id": vitals.patient_id}

@app.get("/triage", response_model=List[TriageAlert])
async def get_active_alerts():
    """Retrieve all critical alerts currently requiring intervention."""
    return alert_history[-10:] # Return last 10 alerts

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting VigorStream Sentinel on Port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)