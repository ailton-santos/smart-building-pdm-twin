import asyncio
from collections import deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from src.ingestion.simulator import generate_pump_reading, stream_telemetry
from src.models.detector import PumpAnomalyDetector

detector = PumpAnomalyDetector(window_size=120, contamination=0.06)
recent_readings: deque[dict] = deque(maxlen=50)
recent_alerts: deque[dict] = deque(maxlen=30)
connected_clients: list[WebSocket] = []


async def telemetry_loop() -> None:
    """Background loop that ingests telemetry, runs anomaly detection, and broadcasts."""
    stream = stream_telemetry(asset_id="PUMP-01", fault_every=25, fault_window=8)
    while True:
        raw = next(stream)
        result = detector.evaluate(raw)
        recent_readings.append(result)

        if result["is_anomaly"]:
            recent_alerts.append(result)

        # Broadcast to all active WebSocket clients (Dashboard / Unreal Engine)
        disconnected = []
        for ws in connected_clients:
            try:
                await ws.send_json(result)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            connected_clients.remove(ws)

        await asyncio.sleep(1.0)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Train baseline on 300 healthy synthetic readings at startup
    healthy_baseline = [generate_pump_reading(step=i, inject_fault=False) for i in range(300)]
    detector.fit_baseline(healthy_baseline)
    task = asyncio.create_task(telemetry_loop())
    yield
    task.cancel()


app = FastAPI(
    title="Building Predictive Maintenance Twin API",
    version="0.1.0",
    description="Real-time telemetry ingestion, time-series cleaning, and anomaly detection.",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "model_trained": detector.is_trained,
        "connected_ws_clients": len(connected_clients),
    }


@app.get("/telemetry/latest")
def get_latest_telemetry(limit: int = 10) -> list[dict]:
    return list(recent_readings)[-limit:]


@app.get("/alerts")
def get_alerts(limit: int = 10) -> list[dict]:
    return list(recent_alerts)[-limit:]


@app.websocket("/ws/telemetry")
async def websocket_telemetry(websocket: WebSocket) -> None:
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            # Keep socket alive; client can optionally send ping messages
            await websocket.receive_text()
    except WebSocketDisconnect:
        if websocket in connected_clients:
            connected_clients.remove(websocket)