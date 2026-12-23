from collections import deque
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

FEATURES = ["current_a", "vibration_mm_s", "temperature_c", "flow_m3_h"]


class PumpAnomalyDetector:
    """Time-series cleaner + Isolation Forest anomaly detector for critical pumps."""

    def __init__(self, window_size: int = 200, contamination: float = 0.08):
        self.window_size = window_size
        self.contamination = contamination
        self.buffer: deque[dict[str, Any]] = deque(maxlen=window_size)
        self.scaler = StandardScaler()
        self.model = IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=42,
        )
        self.is_trained = False

    def fit_baseline(self, baseline_readings: list[dict[str, Any]]) -> None:
        """Train the baseline model using healthy historical/simulated data."""
        df = self._clean_dataframe(pd.DataFrame(baseline_readings))
        X_scaled = self.scaler.fit_transform(df[FEATURES])
        self.model.fit(X_scaled)
        self.is_trained = True

    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values, physical bounds, and rolling smoothing."""
        clean = df.copy()
        for col in FEATURES:
            clean[col] = pd.to_numeric(clean[col], errors="coerce")

        # Clip physically impossible sensor spikes
        clean["current_a"] = clean["current_a"].clip(lower=0.0, upper=100.0)
        clean["vibration_mm_s"] = clean["vibration_mm_s"].clip(lower=0.0, upper=50.0)
        clean["temperature_c"] = clean["temperature_c"].clip(lower=0.0, upper=150.0)
        clean["flow_m3_h"] = clean["flow_m3_h"].clip(lower=0.0, upper=200.0)

        # Forward/backward fill missing sensor values, then median fallback
        clean[FEATURES] = clean[FEATURES].ffill().bfill()
        for col in FEATURES:
            if clean[col].isna().any():
                clean[col] = clean[col].fillna(clean[col].median() if not clean[col].isna().all() else 0.0)

        # Light rolling mean to suppress high-frequency noise
        clean[FEATURES] = clean[FEATURES].rolling(window=3, min_periods=1).mean()
        return clean

    def _diagnose(self, raw: dict[str, Any], is_anomaly: bool) -> tuple[str, str]:
        """Generate a human-readable severity level and probable cause."""
        if not is_anomaly:
            return "NORMAL", "Operating within nominal parameters."

        reasons = []
        if (raw.get("vibration_mm_s") or 0) > 3.5:
            reasons.append("high vibration (possible bearing wear or misalignment)")
        if (raw.get("temperature_c") or 0) > 58.0:
            reasons.append("elevated temperature (possible overheating or low cooling)")
        if (raw.get("current_a") or 0) > 15.0:
            reasons.append("high current draw (overload risk)")
        if (raw.get("flow_m3_h") or 0) < 33.0:
            reasons.append("drop in flow rate (possible cavitation or blockage)")

        if not reasons:
            return "WARNING", "Multivariate deviation detected across sensor readings."

        severity = "CRITICAL" if len(reasons) >= 2 else "WARNING"
        return severity, "; ".join(reasons).capitalize() + "."

    def evaluate(self, reading: dict[str, Any]) -> dict[str, Any]:
        """Clean, score, and return an enriched telemetry payload."""
        if not self.is_trained:
            raise RuntimeError("Model not trained. Call fit_baseline() first.")

        self.buffer.append(reading)
        df = self._clean_dataframe(pd.DataFrame(list(self.buffer)))
        latest_clean = df.iloc[[-1]]

        X_scaled = self.scaler.transform(latest_clean[FEATURES])
        prediction = int(self.model.predict(X_scaled)[0])  # -1 = anomaly, 1 = normal
        anomaly_score = float(self.model.decision_function(X_scaled)[0])  # lower = more anomalous

        is_anomaly = prediction == -1
        severity, diagnosis = self._diagnose(latest_clean.iloc[0].to_dict(), is_anomaly)

        return {
            **reading,
            "cleaned": {col: round(float(latest_clean.iloc[0][col]), 2) for col in FEATURES},
            "is_anomaly": is_anomaly,
            "anomaly_score": round(anomaly_score, 4),
            "severity": severity,
            "diagnosis": diagnosis,
        }