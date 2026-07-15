from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator

class SensorReading(BaseModel):
    field_id: str = Field(min_length=1)
    timestamp: datetime
    soil_moisture: float = Field(ge=0, le=100)
    soil_temperature: float = Field(ge=-10, le=70)
    soil_ph: float = Field(ge=0, le=14)
    nitrogen: float = Field(ge=0, le=300)
    phosphorus: float = Field(ge=0, le=300)
    potassium: float = Field(ge=0, le=300)
    ambient_temperature: float = Field(ge=-20, le=60)
    humidity: float = Field(ge=0, le=100)
    solar_radiation: float = Field(ge=0, le=1500)
    rainfall: float = Field(ge=0, le=300)
    wind_speed: float = Field(ge=0, le=200)
    @field_validator("timestamp")
    @classmethod
    def timezone_aware(cls, value: datetime) -> datetime:
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
