"""Central logging setup. Logs to stdout (container friendly); set LOG_TO_FILE=1 for a file too."""
import logging
import os
import sys
from datetime import datetime

_FORMAT = "[%(asctime)s] %(name)s - %(levelname)s - %(message)s"

handlers = [logging.StreamHandler(sys.stdout)]
if os.getenv("LOG_TO_FILE") == "1":
    os.makedirs("logs", exist_ok=True)
    handlers.append(logging.FileHandler(f"logs/{datetime.now():%Y-%m-%d_%H-%M-%S}.log"))

logging.basicConfig(
    format=_FORMAT,
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    handlers=handlers,
)

logger = logging.getLogger("reviewshield")
