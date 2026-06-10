import logging
import os
from logging.handlers import TimedRotatingFileHandler

from config import load_config
load_config()

log_dir = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(log_dir, exist_ok=True)

file_handler = TimedRotatingFileHandler(
    os.path.join(log_dir, "image-free.log"),
    when="midnight",
    interval=1,
    backupCount=7,           # 保留 7 天
    encoding="utf-8",
)
file_handler.suffix = "%Y-%m-%d.log"
file_handler.setFormatter(logging.Formatter(
    "%(asctime)s [%(name)s] %(levelname)s %(message)s"
))

stream_handler = logging.StreamHandler()
stream_handler.setFormatter(logging.Formatter(
    "%(asctime)s [%(name)s] %(levelname)s %(message)s"
))

logging.basicConfig(
    level=logging.DEBUG,
    handlers=[file_handler, stream_handler],
)
