import json, math, os, random, time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt
from edge_model import EdgeDevice
BROKER=os.getenv('MQTT_BROKER','mosquitto'); INTERVAL=float(os.getenv('SIMULATOR_INTERVAL_SECONDS','5')); mode=os.getenv('SIMULATOR_MODE','normal')
BASELINE_STATE={'soil_moisture':28.,'soil_temperature':25.,'soil_ph':6.7,'nitrogen':42.,'phosphorus':30.,'potassium':38.,'ambient_temperature':27.,'humidity':58.}
state=BASELINE_STATE.copy()
edge=EdgeDevice()
def clip(x,a,b): return max(a,min(b,x))
def on_message(c,u,m):
 global mode,state
 try:
  command=json.loads(m.payload)
  if command.get('action')=='reset':
   state=BASELINE_STATE.copy(); mode='normal'; print('field_reset_to_baseline')
  elif command.get('mode') in ('normal','drought','heatwave','heavy_rain'):
   mode=command['mode']; print(f'mode={mode}')
 except Exception: pass
def on_connect(c,u,flags,reason_code,properties=None):
 c.subscribe('wheat-field/field-001/control')
 print('mqtt_connected; control subscription active')
def reading():
 global state
 hour=(time.time()/60)%24; sun=max(0,math.sin(math.pi*(hour-6)/12))*900; profiles={'normal':(0,0),'drought':(5,-.7),'heatwave':(9,-.35),'heavy_rain':(-2,1.0)}; temp_offset,moisture_delta=profiles.get(mode,(0,0)); rain=18 if mode=='heavy_rain' else 0
 target=24+temp_offset+sun/180; state['ambient_temperature']+=.25*(target-state['ambient_temperature'])+random.uniform(-.5,.5); state['soil_temperature']+=.15*(state['ambient_temperature']-state['soil_temperature'])+random.uniform(-.2,.2)
 state['soil_moisture']=clip(state['soil_moisture']+moisture_delta+rain*.35-random.uniform(.05,.25),5,65); state['humidity']=clip(72-state['ambient_temperature']*.55+rain*.6+random.uniform(-2,2),15,98)
 for n in ('nitrogen','phosphorus','potassium'): state[n]=clip(state[n]-random.uniform(0,.03),1,100)
 return {'field_id':'field-001','timestamp':datetime.now(timezone.utc).isoformat(),**{k:round(v,2) for k,v in state.items()},'solar_radiation':round(sun,2),'rainfall':rain,'wind_speed':round(random.uniform(2,11),2)}
c=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2);c.on_connect=on_connect;c.on_message=on_message;c.reconnect_delay_set(1,30);c.connect_async(BROKER,1883,60);c.loop_start()
while True:
 r=reading(); c.publish('wheat-field/field-001/sensors',json.dumps(r)); c.publish('wheat-field/field-001/edge-telemetry',json.dumps(edge.build(r))); time.sleep(INTERVAL)
