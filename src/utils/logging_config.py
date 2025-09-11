import logging
import logging.config
from .config import Config

def setup_logging():
    logging.config.dictConfig(Config.LOGGING_CONFIG)
