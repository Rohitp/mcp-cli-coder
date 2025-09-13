import os
from dotenv import load_dotenv

load_dotenv()


class _Config:

    # Loads value from .env and sets them as attributes of the class.
    # The .env file should be in the root directory of the project.
    # It is not checked into the codebase
    # Anything thats not in .env can be directly added here or overridden
    def __init__(self):
        for key, value in os.environ.items():
            setattr(self, key, value)


    LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "default",
            "stream": "ext://sys.stdout",
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "formatter": "default",
            "filename": "logs/server.log",
            "maxBytes": 1_000_000,   # 1MB
            "backupCount": 15,        # keep last 15 log files
            "mode": "a",             # append mode; use "w" to overwrite each run
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["console", "file"],
    }
}




# We create a singleton instance of the config class here to be imported in other places so we can directly get config values
Config = _Config()