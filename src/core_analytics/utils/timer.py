"""this module use for count the process of time"""
import logging
import time
from contextlib import contextmanager
logger=logging.getLogger(name="sponge_elt")
@contextmanager
def timer(step_name:str):
    # define a start time
    start=time.perf_counter()
    try:
        yield
    finally:
        elapsed=time.perf_counter()-start
        print(f'{step_name} took {elapsed:.2f} seconds')

