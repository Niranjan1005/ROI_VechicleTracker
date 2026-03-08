import sys

# Local imports
from src import logger, config
from src.video_processor import VideoProcessor

def main():
    # ensure logs directory exists before any logging attempts
    logger.info("Starting the application...")
    
    try:
        logger.info(f"Input: {config.get('video', {}).get('input_path')}")
        logger.info(f"Output: {config.get('video', {}).get('output_path')}")
        logger.info(f"Model: {config.get('model', {}).get('name')}")
        logger.info(f"Device: {config.get('model', {}).get('device')}")
        logger.info(f"ROI points: {len(config.get('video', {}).get('polygon_roi', []))}")

        # Create and run video processor
        processor = VideoProcessor()
        processor.process()

    except Exception as e:
        logger.info(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()