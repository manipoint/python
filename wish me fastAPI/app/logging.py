import logging
from enum import StrEnum

LOG_FORMATE_DEBUG = "%(asctime)s : %(levelname)s : %(message)s : %(filename)s : %(funcName)s : %(lineno)d"

class LogEvent(StrEnum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

def setup_logging(log_level:str =LogEvent.ERROR ):
    
    log_level = log_level.upper()
    log_levels = [level.value for level in LogEvent]
    logging.basicConfig(level=log_level, format=LOG_FORMATE_DEBUG)
    if log_level not in log_levels:
        logging.basicConfig(level=LogEvent.ERROR)
        return
    
    if log_level == LogEvent.DEBUG:
        logging.basicConfig(level=log_level, format=LOG_FORMATE_DEBUG)
        return
    if log_level == LogEvent.INFO:
        logging.basicConfig(level=log_level, format=LOG_FORMATE_DEBUG)
        return
    if log_level == LogEvent.WARNING:
        logging.basicConfig(level=log_level, format=LOG_FORMATE_DEBUG)
        return
    if log_level == LogEvent.ERROR:
        logging.basicConfig(level=log_level, format=LOG_FORMATE_DEBUG)
        return
    if log_level == LogEvent.CRITICAL:
        logging.basicConfig(level=log_level, format=LOG_FORMATE_DEBUG)
        return
    logging.basicConfig(level=log_level)
 
    