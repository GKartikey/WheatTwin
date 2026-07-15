# WheatTwin — Digital Twin-Based Wheat Farming System

WheatTwin is a university-level, end-to-end prototype that converts MQTT sensor telemetry into a current virtual wheat-field state, explainable alerts, and approximate what-if yield scenarios. It is a decision-support demonstration, **not** a validated agronomic forecasting system.

## Architecture and data flow

```mermaid
flowchart LR
  S[Sensor simulator] -->|JSON / MQTT| M[Mosquitto]
  M --> I[Python ingestion service]
  I --> V[Pydantic validation & preprocessing]
  V --> D[(InfluxDB 2.x)]
  V --> T[Digital Twin state rules]
  D --> A[FastAPI]
  T --> A
  A --> R[React / Vite dashboard]
  A --> C[Simulator control topic]
  C --> M
```

The simulator can later be swapped for a real device publishing the same documented payload to `wheat-field/{field_id}/sensors`.

## Stack

React/Vite, Axios, Recharts; FastAPI/Pydantic; MQTT/Mosquitto; InfluxDB 2.x; Docker Compose; pytest. The frontend deliberately receives live data solely through the API.

## Project layout

```
backend/app/       API, models, database repository, twin, simulation model
sensor-simulator/  Temporal IoT field simulator and MQTT publisher
mqtt-ingestion/    MQTT consumer, validation, Influx writes
config/            Central wheat thresholds and scenario coefficients
frontend/          React live dashboard
mosquitto/          Broker configuration
```

## Run it

1. Copy `.env.example` to `.env` and set a non-default token/password.
2. Run `docker compose up --build`.
3. Wait about 10 seconds for the first simulator message and view:

- Dashboard: http://localhost:5173
- Swagger/OpenAPI: http://localhost:8000/docs
- API health: http://localhost:8000/health
- InfluxDB UI: http://localhost:8086 (use `.env` credentials)
- MQTT: `localhost:1883`

`docker compose down -v` removes local Influx data.

## Sensor schema

Each JSON message contains `field_id`, ISO-8601 `timestamp`, `soil_moisture`, `soil_temperature`, `soil_ph`, `nitrogen`, `phosphorus`, `potassium`, `ambient_temperature`, `humidity`, `solar_radiation`, `rainfall`, and `wind_speed`. Pydantic validates realistic basic ranges before storage. Simulator modes are `normal`, `drought`, `heatwave`, and `heavy_rain`; select them in the dashboard or call `POST /api/simulator/mode`.

## Twin logic and alerts

All prototype thresholds live in [wheat_thresholds.yaml](config/wheat_thresholds.yaml). For example, moisture below 15% is critical, 15–22% is low, temperatures of 36°C+ are high stress, pH 6.3–7.0 is optimal, and N/P/K minimums trigger individual nutrient alerts. Alerts expose stable IDs generated from field + condition, preventing duplicate identities for unchanged conditions. Read the latest logical field state from `GET /api/fields/field-001/twin`.

## What-if methodology

`POST /api/fields/{field_id}/simulate` accepts irrigation delay days, fertilizer reduction %, temperature change °C, and rainfall change %. `PrototypeCropModel` begins at 4.8 t/ha and applies transparent bounded penalties from [simulation_parameters.yaml](config/simulation_parameters.yaml). Penalties are amplified when current water stress exists. The response names every contributing factor and must be treated as an approximate educational scenario—not a scientific yield claim. The `CropModel` interface is purposely ready for a future DSSAT or APSIM adapter; neither is simulated or falsely represented as integrated.

## API

`GET /health`, `GET /api/fields`, `GET /api/fields/{field_id}/latest`, `GET /api/fields/{field_id}/history?range=1h`, `GET /api/fields/{field_id}/twin`, `GET /api/fields/{field_id}/alerts`, `POST /api/fields/{field_id}/simulate`, `GET /api/simulator/status`, and `POST /api/simulator/mode`. History also supports `start`, `end`, and `limit`.

## Tests

For backend unit tests locally: `cd backend; pip install -r requirements.txt; $env:PYTHONPATH='.'; pytest -q`. Tests cover sensor validation, moisture and heat rules, pH/NPK classifications, stable alert IDs, and simulation yield changes. Docker Compose provides full integration validation.

## Limitations and next steps

Thresholds and coefficients are documented research-prototype assumptions; calibrate them with local soil analysis, cultivar, growth stage, and agricultural expertise before use in the field. Future work can add device authentication, persisted alert history, field metadata, weather APIs, DSSAT/APSIM adapters, and hardware sensors.
