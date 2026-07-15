from abc import ABC, abstractmethod
from app.core.config import simulation_parameters
from app.models.api import SimulationRequest, TwinState
class CropModel(ABC):
 @abstractmethod
 def simulate(self,state:TwinState,request:SimulationRequest)->dict: ...
class PrototypeCropModel(CropModel):
 """Explainable decision-support formula; not a scientific yield forecast."""
 def simulate(self,state,request):
  p=simulation_parameters(); base=p['base_yield_tonnes_per_hectare']; a=p['assumptions']; penalties=[]
  def add(label, amount, desc):
   if amount: penalties.append((label,amount,desc))
  moisture_multiplier=a['moisture_stress_multiplier'] if state.water_stress in ('HIGH','MODERATE') else 1
  add('Irrigation Delay',request.irrigation_delay_days*a['irrigation_delay_penalty_per_day']*moisture_multiplier,f'{request.irrigation_delay_days}-day irrigation delay increased estimated water stress.')
  add('Fertilizer Reduction',request.fertilizer_reduction_percent*a['fertilizer_reduction_penalty_per_percent'],f'Fertilizer reduction lowers the prototype nutrient score.')
  add('Temperature Increase',max(0,request.temperature_change_celsius)*a['temperature_penalty_per_celsius'],f'Temperature increase raises estimated heat stress.')
  add('Rainfall Change',max(0,-request.rainfall_change_percent)*a['rainfall_change_penalty_per_percent'],f'Reduced rainfall increases estimated water demand.')
  penalty=min(sum(x[1] for x in penalties),.85); simulated=round(base*(1-penalty),2); change=round(-penalty*100,1)
  return {'baseline_yield_tonnes_per_hectare':base,'simulated_yield_tonnes_per_hectare':simulated,'yield_change_percent':change,'risk_level':'HIGH' if penalty>.2 else 'MEDIUM' if penalty>.08 else 'LOW','impact_factors':[{'factor':x[0],'impact':'Negative','description':x[2]} for x in penalties] or [{'factor':'Scenario','impact':'Neutral','description':'No material scenario changes entered.'}],'recommendation':'Avoid delaying irrigation under current water stress.' if request.irrigation_delay_days and state.water_stress!='LOW' else 'Use this approximate result with local agronomic guidance.'}
