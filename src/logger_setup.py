import logging
from logging.handlers import RotatingFileHandler
import os

def setup_logger(filepath: str = 'logs/application.log', level: str = 'INFO', console: bool = True):
    """
    Sets up a logger that writes to the specified file with the given logging level.
    
    Args:
        filepath (str): The path to the log file.
        level (str): The logging level (e.g., 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL').
    """
    os.makedirs('logs', exist_ok=True)
    # Create a logger
    logger = logging.getLogger()
    level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(level)

    # create file handler
    handler = RotatingFileHandler(filename=filepath, maxBytes=10 * 1024 * 1024, backupCount=5)
    handler.setLevel(level)

    # Set log formatter for file handler
    formatter = logging.Formatter('%(lineno)s - %(asctime)s - %(filename)s - %(funcName)s -%(levelname)s - %(message)s')
    handler.setFormatter(formatter)

    # Create a stream handler for console output
    if console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(console_formatter)

        # Add the console handler to the logger
        logger.addHandler(console_handler)

    # add the file handler to the logger
    logger.addHandler(handler)

    return logger

