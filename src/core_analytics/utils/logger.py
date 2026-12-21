"""use the log the track the process of cleaning"""
from pathlib import Path
import sys
import logging

def setup_logger(
    name:str="sponge_elt",
    log_dir:Path|None=None,
    level:int=logging.INFO       
):
    logger=logging.getLogger(name)
    logger.setLevel(level)

    # avoid to repeat if logger is already configured
    if logger.handlers:
        return logger

    formatter=logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)-10s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # get info at console
    console_handler=logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # get the infor at log file
    if log_dir is not None:
        log_dir.mkdir(parents=True,exist_ok=True)
        file_handler=logging.FileHandler(log_dir/"pipeline.log",mode='a',encoding='utf-8')
        file_handler.setFormatter(formatter)
        file_handler.setLevel(level)
        logger.addHandler(file_handler)
    return logger