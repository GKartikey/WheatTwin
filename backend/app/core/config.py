from functools import lru_cache
from pathlib import Path
import os, yaml
from pydantic_settings import BaseSettings

CONFIG_DIR = Path(os.getenv("CONFIG_DIR", str(Path(__file__).resolve().parents[3] / "config")))
class Settings(BaseSettings):
    influx_url: str = "http://influxdb:8086"
    influx_token: str = "wheattwin-dev-token"
    influx_org: str = "wheattwin"
    influx_bucket: str = "wheat_data"
    mqtt_broker: str = "mosquitto"
    mqtt_port: int = 1883
    cors_origins: str = "http://localhost:5173"
    class Config: env_file = ".env"
@lru_cache
def settings() -> Settings: return Settings()
@lru_cache
def thresholds() -> dict:
    return yaml.safe_load((CONFIG_DIR / "wheat_thresholds.yaml").read_text())
@lru_cache
def simulation_parameters() -> dict:
    return yaml.safe_load((CONFIG_DIR / "simulation_parameters.yaml").read_text())
