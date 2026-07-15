from datetime import datetime, timedelta, timezone
import json
import paho.mqtt.publish as publish
from fastapi import APIRouter, HTTPException, Query
from app.models.api import ModeRequest, SimulationRequest
from app.database.influx import repository
from app.digital_twin.engine import twin_engine
from app.simulation.crop_model import PrototypeCropModel
from app.core.config import settings
router=APIRouter(prefix='/api')
simulator_mode_state = 'normal'
def latest_twin(field_id):
 try: reading=repository().latest(field_id)
 except Exception as e: raise HTTPException(503,f'Data store unavailable: {e}')
 if not reading: raise HTTPException(404,f'No readings found for {field_id}')
 return twin_engine.update(reading)
@router.get('/fields')
def fields():
 try: return [{'field_id':f} for f in repository().fields()]
 except Exception as e: raise HTTPException(503,f'Data store unavailable: {e}')
@router.get('/fields/{field_id}/latest')
def latest(field_id:str): return latest_twin(field_id).latest_readings
@router.get('/fields/{field_id}/twin')
def twin(field_id:str): return latest_twin(field_id)
@router.get('/fields/{field_id}/alerts')
def alerts(field_id:str): return latest_twin(field_id).active_alerts
@router.get('/fields/{field_id}/history')
def history(field_id:str, range:str=Query('1h'), start:datetime|None=None,end:datetime|None=None,limit:int=Query(500,le=5000)):
 units={'m':'minutes','h':'hours','d':'days'}
 if start is None:
  try: start=datetime.now(timezone.utc)-timedelta(**{units[range[-1]]:int(range[:-1])})
  except: raise HTTPException(422,'range must look like 1h, 30m, or 7d')
 end=end or datetime.now(timezone.utc)
 try:return repository().history(field_id,start,end,limit)
 except Exception as e:raise HTTPException(503,f'Data store unavailable: {e}')
@router.post('/fields/{field_id}/simulate')
def simulate(field_id:str, request:SimulationRequest): return PrototypeCropModel().simulate(latest_twin(field_id),request)
@router.get('/simulator/status')
def simulator_status(): return {'field_id':'field-001','topic':'wheat-field/field-001/sensors','interval_seconds':5,'mode':simulator_mode_state,'modes':['normal','drought','heatwave','heavy_rain']}
@router.post('/simulator/mode')
def simulator_mode(request:ModeRequest):
 global simulator_mode_state
 if request.mode not in ('normal','drought','heatwave','heavy_rain'): raise HTTPException(422,'Invalid simulator mode')
 s=settings()
 try: publish.single('wheat-field/field-001/control',json.dumps({'mode':request.mode}),hostname=s.mqtt_broker,port=s.mqtt_port)
 except Exception as e: raise HTTPException(503,f'MQTT unavailable: {e}')
 simulator_mode_state=request.mode
 return {'mode':request.mode,'message':'Simulator mode command published'}
@router.post('/simulator/reset')
def simulator_reset():
 global simulator_mode_state
 s=settings()
 try: publish.single('wheat-field/field-001/control',json.dumps({'action':'reset'}),hostname=s.mqtt_broker,port=s.mqtt_port)
 except Exception as e: raise HTTPException(503,f'MQTT unavailable: {e}')
 simulator_mode_state='normal'
 return {'mode':'normal','message':'Simulator physical field state reset to documented baseline; history is retained.'}
