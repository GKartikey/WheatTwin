from datetime import datetime, timedelta, timezone
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from app.core.config import settings
from app.models.sensor import SensorReading
class InfluxRepository:
 def __init__(self):
  s=settings(); self.s=s; self.client=InfluxDBClient(url=s.influx_url,token=s.influx_token,org=s.influx_org); self.write_api=self.client.write_api(write_options=SYNCHRONOUS); self.query_api=self.client.query_api()
 def write(self,r:SensorReading):
  point=Point('field_sensor_readings').tag('field_id',r.field_id).time(r.timestamp,WritePrecision.NS)
  for name in r.model_fields: 
   if name not in ('field_id','timestamp'): point.field(name,getattr(r,name))
  self.write_api.write(bucket=self.s.influx_bucket,record=point)
 def history(self,field_id:str,start:datetime,end:datetime,limit:int=500)->list[SensorReading]:
  q=f'''from(bucket: "{self.s.influx_bucket}") |> range(start: {start.isoformat()}, stop: {end.isoformat()}) |> filter(fn: (r) => r._measurement == "field_sensor_readings" and r.field_id == "{field_id}") |> pivot(rowKey:["_time"], columnKey:["_field"], valueColumn:"_value") |> sort(columns:["_time"], desc:true) |> limit(n:{limit})'''
  rows=[]
  for table in self.query_api.query(q):
   for record in table.records:
    d=record.values; rows.append(SensorReading(field_id=field_id,timestamp=d['_time'],**{k:d[k] for k in SensorReading.model_fields if k not in ('field_id','timestamp')}))
  return rows
 def latest(self,field_id:str):
  result=self.history(field_id,datetime.now(timezone.utc)-timedelta(days=30),datetime.now(timezone.utc),1)
  return result[0] if result else None
 def fields(self):
  q=f'''from(bucket: "{self.s.influx_bucket}") |> range(start: -30d) |> filter(fn:(r)=>r._measurement=="field_sensor_readings") |> keep(columns:["field_id"]) |> distinct(column:"field_id")'''
  return [r.values['field_id'] for t in self.query_api.query(q) for r in t.records]

_repo=None
def repository():
 global _repo
 if _repo is None: _repo=InfluxRepository()
 return _repo
