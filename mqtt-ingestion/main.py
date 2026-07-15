import json, logging, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import paho.mqtt.client as mqtt
from pydantic import ValidationError
from app.core.config import settings
from app.models.sensor import SensorReading
from app.database.influx import repository
from app.digital_twin.engine import twin_engine
logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s %(message)s'); log=logging.getLogger('ingestion')
def on_connect(client,userdata,flags,reason_code,properties=None):
 log.info('mqtt_connected',extra={'reason':str(reason_code)}); client.subscribe('wheat-field/+/sensors')
def on_message(client,userdata,message):
 try:
  reading=SensorReading.model_validate(json.loads(message.payload)); repository().write(reading); twin_engine.update(reading); log.info('reading_stored',extra={'field_id':reading.field_id})
 except (json.JSONDecodeError,ValidationError,ValueError) as e: log.warning('invalid_reading',extra={'error':str(e)})
 except Exception: log.exception('ingestion_failure')
s=settings(); c=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2); c.on_connect=on_connect;c.on_message=on_message;c.reconnect_delay_set(1,30);c.connect_async(s.mqtt_broker,s.mqtt_port,60);c.loop_forever()
