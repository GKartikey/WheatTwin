from datetime import datetime
from pydantic import BaseModel, Field
from .sensor import SensorReading
class ModeRequest(BaseModel): mode: str
class SimulationRequest(BaseModel):
    irrigation_delay_days: int = Field(default=0, ge=0, le=30)
    fertilizer_reduction_percent: float = Field(default=0, ge=0, le=100)
    temperature_change_celsius: float = Field(default=0, ge=-10, le=15)
    rainfall_change_percent: float = Field(default=0, ge=-100, le=200)
class Alert(BaseModel):
    alert_id: str; field_id: str; type: str; severity: str; message: str; recommendation: str; timestamp: datetime
class TwinState(BaseModel):
    field_id: str; latest_readings: SensorReading; overall_status: str; soil_moisture_status: str; temperature_stress: str; ph_status: str
    nutrient_status: dict[str,str]; water_stress: str; environmental_risk: str; active_alerts: list[Alert]; recommendations: list[str]; last_updated: datetime
