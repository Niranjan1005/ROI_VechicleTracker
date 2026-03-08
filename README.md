# ROI_Vehicle_Detection

**Version:** 0.1.0

See [CHANGELOG](CHANGELOG.md) for details on releases and updates.

A lightweight video processing application that uses YOLO tracking to monitor vehicles within a region of interest (ROI). ROI detection employs a ray casting algorithm to determine whether tracked objects are inside the polygon (see [Rosetta Code](https://rosettacode.org/wiki/Ray-casting_algorithm) for details). Designed for flexible configuration and simple logging.

## Features

- Reads configuration from `configs/config.json` with sensible defaults
- Uses the Ultralytics YOLO model for object detection (based on the YOLO family of algorithms, see https://arxiv.org/abs/1506.02640; implementation at https://github.com/ultralytics/ultralytics) and ByteTrack tracker
- Draws ROI and tracked bounding boxes with duration timers
- Logging to file and console with configurable levels

## Getting Started

### Requirements

- Python 3.8+ (virtual environment recommended)
- OpenCV
- Ultralytics YOLO

### Installation

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1  # or source .venv/bin/activate on Unix
pip install -r requirements.txt
```

### Configuration

Edit `configs/config.json` to set input/output video paths, ROI points, model settings, and logging.
A default configuration will be generated if the file is missing.

### Running

```bash
python main.py
```

Logs are written to `logs/application.log` by default.

### Docker

Build and run using Docker:

```bash
docker build -t ROI_Vehicle_Detection .
docker run --rm -v "${PWD}/logs:/app/logs" -v "${PWD}/output:/app/output" ROI_Vehicle_Detection
```

Or use the provided compose file:

```bash
docker-compose up --build
```

Both approaches mount `logs` and `output` volumes for persistence.

## Project Structure

```
main.py
configs/
  config.json
src/
  logger_setup.py
  utils.py
  video_processor.py
  timer.py
```
