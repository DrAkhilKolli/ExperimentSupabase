from loguru import logger
import os
from dotenv import load_dotenv

load_dotenv()
AUDIT_LOG_PATH = os.getenv("AUDIT_LOG_PATH", "./audit.log")
logger.add(AUDIT_LOG_PATH, rotation="10 MB", retention="10 days")

def audit(actor: str, action: str, details: dict):
    logger.bind(actor=actor, action=action).info(details)