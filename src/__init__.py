from .timer import ObjectTimer
from .logger_setup import setup_logger
from .utils import load_config, get_device

# Load the configuration first so that logging settings are available
config = load_config()

# Initialize the logger using configuration values
log_cfg = config.get("logging", {}) if isinstance(config, dict) else {}
logger = setup_logger(
    level=log_cfg.get("level", "INFO"),
    console=log_cfg.get("console", True),
)

# Set the device for model inference
device = config.get("model", {}).get("device") or get_device()


# Object Timer
timer = ObjectTimer()