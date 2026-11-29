# WS3900 Live Weather Gauges for Linux

A lightweight, dark-mode native desktop weather instrument panel built in Python (`tkinter`) for Ecowitt weather stations running CumulusMX on Linux.

![WS3900 Live Weather Gauges](assets/screenshot.png)

## Features
- **Zero Web Browser Required:** Runs as a standalone, resizable native Linux desktop window.
- **Three Live Analog Dials:** Outdoor Temperature (with daily high/low markers), Wind Speed & Gust (0–100+ mph scale), and a rotating 16-point Wind Direction Compass.
- **Live Station Metrics:** Displays Feels Like temperature, Indoor Temperature, Humidity & Dew Point, Barometer, and Daily Rainfall.
- **16-Second Real-Time Sync:** Reads directly from CumulusMX's local `realtimegauges.txt` JSON output.

## Requirements
- Python 3 with `tkinter` (`sudo dnf install python3-tkinter` on Fedora)
- CumulusMX configured with Local Copy enabled (`realtimegauges.txt` written to `~/weather_web/realtimegauges.txt`)

## Quick Start
```bash
chmod +x weather_gauges.py
./weather_gauges.py
```
