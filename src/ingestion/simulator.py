import json
import math
import random
import time
from datetime import datetime, timezone
from typing import Iterator

try:
    import paho.mqtt.client as mqtt
except ImportError:
    mqtt = None


def generate_pump_reading(step: int, asset_id: str = "PUMP-01", inject_fault: bool = False) -> dict:
    """Generate a single synthetic telemetry reading for a building water pump."""
    # Baseline cyclic load (simulating building demand across time)
    cycle = math.sin(step * 0.1)

    current_a = 12.5 + 1.2 * cycle + random.gauss(0, 0.25)
    vibration_mm_s = 1.8 + 0.2 * cycle + random.gauss(0, 0.08)
    temperature_c = 46.0 + 2.0 * cycle + random.gauss(0, 0.4)
    flow_m3_h = 38.0 + 3.0 * cycle + random.gauss(0, 0.5)

    # Simulate progressive bearing wear / overheating fault
    if inject_fault:
        severity = min(1.0, (step % 40) / 20.0 + 0.35)
        current_a += 4.2 * severity + random.gauss(0, 0.4)
        vibration_mm_s += 3.8 * severity + random.gauss(0, 0.25)
        temperature_c += 18.0 * severity + random.gauss(0, 0.8)
        flow_m3_h -= 7.5 * severity + random.gauss(0, 0.6)

    # Occasionally inject a dirty sensor value (to exercise the cleaning step)
    if random.random() < 0.02:
        temperature_c = None

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "asset_id": asset_id,
        "current_a": round(current_a, 2) if current_a is not None else None,
        "vibration_mm_s": round(vibration_mm_s, 2),
        "temperature_c": round(temperature_c, 2) if temperature_c is not None else None,
        "flow_m3_h": round(max(0.0, flow_m3_h), 2),
    }


def stream_telemetry(asset_id: str = "PUMP-01", fault_every: int = 25, fault_window: int = 8) -> Iterator[dict]:
    """Yield continuous readings with periodic fault windows for testing."""
    step = 0
    while True:
        inject_fault = (step % fault_every) >= (fault_every - fault_window)
        yield generate_pump_reading(step=step, asset_id=asset_id, inject_fault=inject_fault)
        step += 1


def publish_to_mqtt(
    broker_host: str = "localhost",
    broker_port: int = 1883,
    topic: str = "building/pumps/telemetry",
    interval_sec: float = 1.0,
) -> None:
    """Publish simulated pump telemetry to an MQTT broker."""
    if mqtt is None:
        raise RuntimeError("paho-mqtt is not installed. Run: pip install paho-mqtt")

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.connect(broker_host, broker_port, keepalive=60)
    client.loop_start()

    print(f"Publishing telemetry to mqtt://{broker_host}:{broker_port}/{topic} ...")
    try:
        for reading in stream_telemetry():
            client.publish(topic, json.dumps(reading))
            print(f"[SENT] {reading}")
            time.sleep(interval_sec)
    except KeyboardInterrupt:
        print("Stopped MQTT simulator.")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    publish_to_mqtt()