"""This module is used to get the overview of the data"""
from core_analytics.utils.timer import timer
from core_analytics.utils.logger import setup_logger
from core_analytics.config import RAW_DATA_DIR,LOGS_DIR
import pandas as pd

RAW_DATA_FILE=RAW_DATA_DIR/"Holistic Data Set.xlsx"
logger=setup_logger(log_dir=LOGS_DIR,log_file='01_profile.log')
def load_raw_file()->pd.DataFrame:

    if not RAW_DATA_FILE.exists():
        raise FileNotFoundError(f'failed to find the raw date file: {RAW_DATA_FILE}')
    with timer('! READ RAW DATA'):
        df=pd.read_excel(RAW_DATA_FILE,engine="openpyxl")
    return df

def get_data_info():
    raw_df=load_raw_file()
    with timer("REPORT DATA"):
        # ====== 1. get the whole description of data (rows and columns) and check the first 5 rows=========
        rows,cols=raw_df.shape
        logger.info(f'👀=== Here is the preview(first 10 rows of the dataset) ===\n{raw_df.head(10).to_string()}')        
        logger.info(f'The dimension for the dataset is: {rows} rows x {cols} cols\n')

        # ====== 2. get the data type of the dataset
        logger.info(f'\n\n📒 ==== data types =====\n{raw_df.dtypes.to_string()}')

        # ====== 3. get the missing pct of the dataset and decreasing order for 10 ======
        missing_pct=(raw_df.isna().mean()*100.0).sort_values(ascending=False).head(10).round(2)
        if missing_pct.any() > 70:
            logger.warning(f'\n\n⚠️ there are many missing data, please go for check!')
        logger.info(f'The missing rate for dataset is: {missing_pct} %')

        # ====== 4. see the statistic inforamtion from data ========
        logger.info(raw_df.describe().round(2).to_string())


        # ====== 5. check duplication or primary key =======
        # p.s. in this case, Guess: this is the combination primary key, depend on site & date
        dup=raw_df.duplicated().sum()
        no_dup_pk=raw_df.duplicated(subset=['Site','Date']).sum()==0
        no_null_key=raw_df[['Site','Date']].notna().all().all()

        is_valid_pri_k=no_dup_pk and no_null_key
        if is_valid_pri_k:
            logger.info(f'Consider (site & date) combination as primary key.')
        logger.info(f'There are: {dup} duplicated rows in the dataset.')


        # ====== 6. check the normal range for some of the columns ======;
        # becareful: do not mix the missing & outlier;
        long_num=pd.to_numeric(raw_df['Long'],errors='coerce')
        lat_num=pd.to_numeric(raw_df['Lat'],errors='coerce')

        # 1.get the non-numeric element
        bad_fmt_long=(raw_df['Long'].notna() & long_num.isna()).mean()*100
        bad_fmt_lat=(raw_df['Long'].notna() & lat_num.isna()).mean()*100


        # 2. check the outlier
        outlier_long = (long_num.notna() & ~long_num.between(-180, 180)).mean() * 100
        outlier_lat = (lat_num.notna() & ~lat_num.between(-90, 90)).mean() * 100


        if bad_fmt_long > 0:
            logger.info(f'The non-numeric format rate for "Long" is: {bad_fmt_long:.2f}%')
        if bad_fmt_lat > 0:
            logger.info(f'The non-numeric format rate for "Lat" is: {bad_fmt_lat:.2f}%')
        if outlier_long > 0:
            logger.info(f'The outlier rate for column "Long" is: {outlier_long:.2f}%')
        if outlier_lat > 0:
            logger.info(f'The outlier rate for column "Lat" is: {outlier_lat:.2f}%')



if __name__ == "__main__":
    get_data_info()