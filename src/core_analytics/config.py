from pathlib import Path
from core_analytics.utils.logger import setup_logger
# define the root path
PROJECT_ROOT=Path(__file__).resolve().parents[2]

DATA_DIR=PROJECT_ROOT/"data"
RAW_DATA_DIR=DATA_DIR/"01_raw"
INTERIM_DATA_DIR=DATA_DIR/"02_interim"
PROCESSED_DATA_DIR=DATA_DIR/"03_processed"
LOGS_DIR=PROJECT_ROOT/"logs"

logger=setup_logger(name="sponge_elt",log_dir=LOGS_DIR)
def verify_proj_structure()->None:
    require_dir=[RAW_DATA_DIR,INTERIM_DATA_DIR,PROCESSED_DATA_DIR]
    for d in require_dir:
        if not d.exists(): # if not exists, just try to rebuild
            d.mkdir(parents=True,exist_ok=True)
            logger.warning(f'⚠️ the initial directory is not exist, but rebuild as {d}')


if __name__=="__main__":
    verify_proj_structure
    logger.info(f'✅Project root:{PROJECT_ROOT}')
    logger.info(f'✅Raw Data root: {RAW_DATA_DIR}')
    logger.info(f'✅logging root: {LOGS_DIR}')

