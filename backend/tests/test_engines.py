from datetime import datetime, timezone
from app.models.sensor import SensorReading
from app.digital_twin.engine import DigitalTwinEngine
from app.models.api import SimulationRequest
from app.simulation.crop_model import PrototypeCropModel
def reading(**overrides):
 d=dict(field_id='field-001',timestamp=datetime.now(timezone.utc),soil_moisture=28,soil_temperature=25,soil_ph=6.7,nitrogen=42,phosphorus=30,potassium=38,ambient_temperature=26,humidity=55,solar_radiation=500,rainfall=0,wind_speed=6);d.update(overrides);return SensorReading(**d)
def test_sensor_validation_rejects_invalid_ph():
 import pytest
 with pytest.raises(Exception): reading(soil_ph=20)
def test_low_moisture_generates_high_alert():
 s=DigitalTwinEngine().update(reading(soil_moisture=12)); assert s.soil_moisture_status=='CRITICAL'; assert any(a.type=='SOIL_MOISTURE' and a.severity=='HIGH' for a in s.active_alerts)
def test_heat_and_ph_and_npk_statuses():
 s=DigitalTwinEngine().update(reading(ambient_temperature=38,soil_ph=5.5,nitrogen=10,phosphorus=10,potassium=10));assert s.temperature_stress=='HIGH';assert s.ph_status=='LOW';assert all(v=='LOW' for v in s.nutrient_status.values())
def test_alert_ids_are_deduplicated_between_updates():
 e=DigitalTwinEngine();a=e.update(reading(soil_moisture=12)).active_alerts[0].alert_id;b=e.update(reading(soil_moisture=12)).active_alerts[0].alert_id;assert a==b
def test_simulation_reduces_yield_with_delay():
 state=DigitalTwinEngine().update(reading(soil_moisture=12));out=PrototypeCropModel().simulate(state,SimulationRequest(irrigation_delay_days=3));assert out['simulated_yield_tonnes_per_hectare']<out['baseline_yield_tonnes_per_hectare'];assert out['yield_change_percent']<0
