# RoadSenseAI Pothole Detection Dataset

## Overview
A balanced binary image classification dataset created for **RoadSenseAI**, containing **20 high-resolution road surface images** split evenly between `pothole` (10 images) and `no_pothole` (10 images).

## Dataset Structure
```text
RoadSenseAI-Pothole-Dataset/
├── pothole/          # 10 images of roads with potholes (pothole_001.png - pothole_010.png)
├── no_pothole/       # 10 images of clean/intact roads (no_pothole_001.png - no_pothole_010.png)
├── metadata.csv      # Image labels and environmental attributes
└── README.md         # Dataset documentation
```

## Metadata Columns
- `filename`: Relative path to the image file
- `label`: Target class (`pothole` or `no_pothole`)
- `surface_type`: Road pavement material (`asphalt`, `concrete`)
- `road_setting`: Environment/perspective (`urban`, `urban_dashcam`, `suburban`, `residential`, `highway`, `rural`, `rural_monsoon`, `semi_urban`)
- `weather`: Surface/weather condition (`dry`, `rainy`)
- `lighting`: Lighting condition (`daylight`, `sunny`, `afternoon`, `overcast`, `dusk`)

## Intended Use
Suitable for training and benchmarking computer vision models (e.g., ResNet, MobileNet, EfficientNet, ViT) on binary road damage classification.
