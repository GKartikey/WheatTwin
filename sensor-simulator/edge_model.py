"""Conceptual COA edge-device model. It is not hardware, ISA emulation, or cycle-accurate simulation."""
from collections import deque
from datetime import datetime, timezone
import json

SENSORS=[('soil_moisture','Soil Moisture','analog','ADC','ADC0','%'),('soil_ph','Soil pH','analog','ADC','ADC1','pH'),('solar_radiation','Solar Radiation','analog','ADC','ADC2','W/m²'),('soil_temperature','Soil Temperature','digital','I2C','I2C0','°C'),('ambient_temperature','Ambient Temperature / Humidity','digital','single-wire GPIO','GPIO4','°C'),('nitrogen','NPK','digital','UART / RS485','UART1','mg/kg'),('rainfall','Rainfall','digital','GPIO pulse','GPIO12','mm'),('wind_speed','Wind Speed','digital','GPIO pulse','GPIO14','km/h')]
class EdgeDevice:
 def __init__(self): self.cycle=0;self.trace=deque(maxlen=24);self.buffer=deque(maxlen=16);self.reg={f'R{i}':'0' for i in range(8)}|{'PC':'0x0000','IR':'IDLE'}
 def adc(self,v,maximum):
  vin=max(0,min(3.3,3.3*v/maximum));return vin,round(vin/3.3*4095)
 def build(self,reading):
  self.cycle+=1;adc=[]
  for key,name,typ,interface,ch,unit in SENSORS:
   if typ=='analog':
    vmax=100 if key=='soil_moisture' else 14 if key=='soil_ph' else 1000;vin,code=self.adc(reading[key],vmax);adc.append({'channel':ch,'sensor_name':name,'adc_resolution':12,'reference_voltage':3.3,'input_voltage':round(vin,3),'maximum_adc_code':4095,'adc_output_code':code,'processed_value':reading[key],'conversion_timestamp':reading['timestamp']})
  packet=json.dumps(reading,separators=(',',':'));self.buffer.append(packet);steps=[('FETCH','SENSOR_READ ADC0','Acquire conceptual sensor input'),('DECODE','IDENTIFY_SENSOR_INTERFACE','Select ADC/digital interface'),('EXECUTE','ADC_CONVERT ADC0','Convert soil moisture voltage to 12-bit code'),('EXECUTE','NORMALIZE R1','Produce engineering value'),('STORE','STORE R2 SENSOR_BUFFER','Buffer validated reading'),('TRANSMIT','NETWORK_SEND MQTT_TX_BUFFER','Send encoded MQTT packet')]
  for stage,inst,desc in steps:
   self.reg['PC']=f'0x{len(self.trace)+1:04X}';self.reg['IR']=inst;self.trace.append({'sequence_number':len(self.trace)+1,'stage':stage,'pseudo_instruction':inst,'description':desc,'timestamp':datetime.now(timezone.utc).isoformat()})
  self.reg.update({'R0':'ADC0','R1':str(adc[0]['adc_output_code']),'R2':str(reading['soil_moisture']),'R3':'VALID','R4':str(len(self.buffer)),'R5':str(len(packet)),'R6':str(self.cycle),'R7':'0'})
  return {'field_id':reading['field_id'],'timestamp':reading['timestamp'],'simulated_coa_model':True,'processor':{'name':'Conceptual Edge Processor','architecture':'Conceptual 32-bit MCU organisation','simulated_clock':'80 MHz simulated','status':'ACTIVE','current_stage':'TRANSMIT','current_pseudo_instruction':self.reg['IR'],'completed_acquisition_cycles':self.cycle,'recent_instruction_trace':list(self.trace)},'registers':self.reg,'adc_state':adc[0],'memory_regions':[{'region_name':'Sensor Reading Buffer','purpose':'bounded RAM readings','used_bytes':sum(map(len,self.buffer)),'allocated_bytes':4096},{'region_name':'MQTT TX Packet Buffer','purpose':'encoded packet','used_bytes':len(packet),'allocated_bytes':1024},{'region_name':'Intermediate Processing State','purpose':'conceptual execution state','used_bytes':256,'allocated_bytes':512},{'region_name':'Runtime Device State','purpose':'mode and environment','used_bytes':len(json.dumps(reading)),'allocated_bytes':1024}],'sensor_interfaces':[{'sensor_id':x[0],'human_readable_name':x[1],'sensor_type':x[2],'interface_type':x[3],'channel':x[4],'unit':x[5]} for x in SENSORS],'packet_size_bytes':len(packet),'last_transmission_timestamp':reading['timestamp']}
