# 🛣️ RoadSense AI

**An AI-powered pothole monitoring prototype** that detects road defects, records reports, and displays them on an interactive dashboard.

> ⚠️ This is a prototype. The dashboard demo uses simulated data, the labeled dataset is small, and the hardware code has not yet been verified on physical devices.

## ✨ Features

- 🤖 Pothole detection using YOLO
- 🗺️ Interactive dashboard with a Leaflet map
- 🧾 Flask API for receiving and managing detection reports
- 💾 SQLite storage for reports and sensor events
- 📊 Severity estimates based on detection confidence, bounding-box size, and optional vibration data
- 🧪 Simulation mode for demonstrating the dashboard without a camera or sensors

## 🧰 Technology

| Part | Technology |
|---|---|
| Detection | Python, YOLO, OpenCV |
| Backend | Python, Flask |
| Database | SQLite |
| Dashboard | HTML, CSS, JavaScript, Leaflet |
| Prototype hardware | Raspberry Pi Pico, GPS, vibration sensor |

## 📁 Project structure

```text
RoadSense_AI/
├── backend/                    # Flask API, database access, severity rules
├── database/                   # SQLite schema and local database
├── dataset/
│   ├── RoadSenseAI-Pothole-Dataset/  # Original classification images
│   └── RoadSenseAI-YOLO-Split/       # YOLO images, labels, and data.yaml
├── frontend/                   # Dashboard files
├── hardware/                   # Pico code and PC serial bridge
├── models/                     # YOLO model weights
├── scripts/                    # Training and dataset utilities
├── simulate/                   # Simulated detection data
└── vision/                     # YOLO detection and backend client