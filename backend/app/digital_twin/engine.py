"""Transparent threshold-based wheat field state engine; values are prototype assumptions."""
from datetime import datetime
from uuid import uuid5, NAMESPACE_URL
from app.core.config import thresholds
from app.models.sensor import SensorReading
from app.models.api import Alert, TwinState

class DigitalTwinEngine:
    def __init__(self): self.states: dict[str, TwinState] = {}
    def update(self, reading: SensorReading) -> TwinState:
        t=thresholds(); alerts=[]; rec=[]
        moisture = "CRITICAL" if reading.soil_moisture < t['soil_moisture']['critical_low'] else "LOW" if reading.soil_moisture < t['soil_moisture']['low'] else "HIGH" if reading.soil_moisture > t['soil_moisture']['high'] else "OPTIMAL"
        temp = "SEVERE" if reading.ambient_temperature >= t['ambient_temperature']['critical_high'] else "HIGH" if reading.ambient_temperature >= t['ambient_temperature']['high'] else "MODERATE" if reading.ambient_temperature >= t['ambient_temperature']['moderate_high'] else "NONE"
        ph = "LOW" if reading.soil_ph < t['soil_ph']['minimum'] else "HIGH" if reading.soil_ph > t['soil_ph']['maximum'] else "OPTIMAL" if t['soil_ph']['optimal_min'] <= reading.soil_ph <= t['soil_ph']['optimal_max'] else "MARGINAL"
        nutrients={n:("LOW" if getattr(reading,n)<v['low'] else "NORMAL") for n,v in t['nutrients'].items()}
        def alert(kind,severity,msg,recommendation):
            alerts.append(Alert(alert_id=str(uuid5(NAMESPACE_URL, f"{reading.field_id}:{kind}")),field_id=reading.field_id,type=kind,severity=severity,message=msg,recommendation=recommendation,timestamp=reading.timestamp)); rec.append(recommendation)
        if moisture in ('LOW','CRITICAL'): alert('SOIL_MOISTURE', 'HIGH' if moisture=='CRITICAL' else 'MEDIUM', 'Low soil moisture detected', 'Consider irrigation within the next 24 hours.')
        if temp != 'NONE': alert('HEAT_STRESS','HIGH' if temp in ('HIGH','SEVERE') else 'MEDIUM','Elevated ambient temperature may stress wheat','Monitor crop heat stress and maintain adequate irrigation.')
        if ph not in ('OPTIMAL','MARGINAL'): alert('SOIL_PH','MEDIUM','Soil pH is outside the wheat suitability range','Test soil and apply suitable amendments based on agronomic advice.')
        for nutrient,status in nutrients.items():
            if status=='LOW': alert(f'{nutrient.upper()}_LOW','MEDIUM',f'Low {nutrient} level detected',f'Consider a soil-test-guided {nutrient} fertilizer application.')
        if reading.rainfall >= t['rainfall']['heavy_mm'] or moisture=='HIGH': alert('WATERLOGGING','HIGH','Heavy rainfall or excess soil moisture creates waterlogging risk','Check drainage and avoid additional irrigation.')
        status='CRITICAL' if any(a.severity=='CRITICAL' for a in alerts) else 'WARNING' if alerts else 'OPTIMAL'
        risk='HIGH' if moisture=='CRITICAL' or temp in ('HIGH','SEVERE') else 'MODERATE' if alerts else 'LOW'
        state=TwinState(field_id=reading.field_id,latest_readings=reading,overall_status=status,soil_moisture_status=moisture,temperature_stress=temp,ph_status=ph,nutrient_status=nutrients,water_stress='HIGH' if moisture=='CRITICAL' else 'MODERATE' if moisture=='LOW' else 'LOW',environmental_risk=risk,active_alerts=alerts,recommendations=list(dict.fromkeys(rec)),last_updated=reading.timestamp)
        self.states[reading.field_id]=state; return state
    def get(self, field_id: str) -> TwinState | None: return self.states.get(field_id)
twin_engine=DigitalTwinEngine()
