import logging
import sys
import os

def setup_logger():
    log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
    
    logger = logging.getLogger("GitHubTriageAgent")
    logger.setLevel(log_level)

    handler = logging.StreamHandler(sys.stdout)
    # Basic formatter, you can customize this
    formatter = logging.Formatter('%(asctime)s - [%(levelname)s] - %(message)s')
    handler.setFormatter(formatter)

    # Avoid adding handlers multiple times
    if not logger.handlers:
        logger.addHandler(handler)
        
    return logger

logger = setup_logger()
