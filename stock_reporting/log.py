
import logging
"""basics logging functions"""
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
    handlers=[
        logging.FileHandler("store_audit.log", mode="w"),
        logging.StreamHandler(),
    ],
)
