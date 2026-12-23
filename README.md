# Building Predictive Maintenance Twin

![Status](https://img.shields.io/badge/Status-Work%20in%20Progress-yellow?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11+-blue?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat-square&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=flat-square&logo=docker&logoColor=white)
![Unreal Engine](https://img.shields.io/badge/3D%20Layer-Unreal%20Engine%205.9%20(Optional)-313131?style=flat-square&logo=unrealengine&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

> **Work in Progress:** This solution is actively under development. Core architecture, telemetry simulation, and anomaly detection workflows are being iteratively refined before field validation and full documentation.

An IoT-driven predictive maintenance and anomaly detection pipeline for critical building systems (**HVAC, water pumps, and electrical panels**), designed to turn operational telemetry into actionable maintenance alerts — with an optional **3D Digital Twin** visualization layer (BIM / Datasmith / Unreal Engine 5.9).

<!-- Uncomment once you add your preview image or GIF to docs/ -->
<!-- ![System Preview](docs/preview.png) -->

---

## 🎯 The Problem & Real-World Value

Unplanned downtime in residential condominiums, hospitals, and commercial buildings typically costs **3× more** than scheduled preventive maintenance, while causing resident complaints, service interruptions, and energy waste.

Instead of building a heavy 3D showcase first, this project prioritizes **operational reliability and ROI**:

* **Early Fault Detection:** Flags abnormal trends (e.g., current spikes, bearing overheating, efficiency drops) before catastrophic equipment failure.
* **Actionable Alerts:** Focuses on clear diagnostic signals for facility managers rather than forcing non-technical staff to navigate complex 3D software daily.
* **Optional 3D Context:** Connects to Unreal Engine 5.9 / Datasmith only as an executive visualization and energy retrofit simulation layer.

---

## 🏗️ Architecture

```text
[Building Sensors / Telemetry Simulator (MQTT / Python)]
                         │
                         ▼
          [Time-Series Storage (PostgreSQL)]
                         │
                         ▼
       [Anomaly Detection Engine (PyTorch / scikit-learn)]
                         │
                         ▼
            [FastAPI REST & WebSocket Layer]
                  │                 │
                  ▼                 ▼
       [Alerts & Dashboard]   [Optional 3D Digital Twin (UE 5.9)]
```

---

## 📂 Repository Structure

```text
building-predictive-maintenance-twin/
├── data/                # Synthetic or anonymized telemetry samples
├── docs/                # Architecture diagrams and UI previews
├── src/
│   ├── api/             # FastAPI endpoints & WebSocket stream
│   ├── ingestion/       # Telemetry simulator / MQTT consumer
│   └── models/          # Anomaly detection pipeline
├── .env.example         # Environment variables template
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start (Draft)

> *Note: Setup steps may change as the pipeline evolves.*

1. **Clone the repository**
   ```bash
   git clone https://github.com/ailton-santos/building-predictive-maintenance-twin.git
   cd building-predictive-maintenance-twin
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

3. **Run with Docker Compose**
   ```bash
   docker compose up --build
   ```

4. **Access API documentation**
   Open `http://localhost:8000/docs` in your browser.

---

## 🗺️ Roadmap

- [x] Define real-world scope & system architecture (data-first approach)
- [ ] Implement synthetic telemetry generator (pumps, HVAC, electrical loads)
- [ ] Build anomaly detection baseline (*Isolation Forest* / *LSTM Autoencoder*)
- [ ] Expose real-time alerts via FastAPI & WebSocket
- [ ] Add sample dashboard preview & GIF to `docs/`
- [ ] Integrate optional 3D Digital Twin layer (BIM + Datasmith + Unreal Engine 5.9)
- [ ] Pilot validation with real sensor/PLC data (MQTT) and energy retrofit estimator

---

## 👤 Author

**Ailton José dos Santos (Tom)**  
Civil, Control & Automation Engineer | AI & Systems Engineer  
[GitHub](https://github.com/ailton-santos)

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.