import pandas as pd
from django.core.exceptions import ValidationError
from .models import Stock

def process_csv_file(ticker, csv_file):
    """Creates Stocks for submitted CSV"""
    print(ticker)
    df = pd.read_csv(
        csv_file,
        parse_dates =['datetime'],
        na_values=['N/A', 'null', '-', ''],
        on_bad_lines="skip"
    ) 
    errors = []
    # can't do if df because df is an object and is always truthy, it exists
    if df.empty:
        errors.append("CSV file is empty")
    # check columns
    df.columns = df.columns.str.strip().str.lower()

    required_cols = {'datetime', 'open', 'high', 'low', 'close', 'volume'}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        errors.append(f"Missing required columns: {missing_cols}")
    # check for nulls
    if df.isnull().any().any():
        null_counts = df.isnull().sum()
        null_cols = null_counts[null_counts > 0]
        null_dict = {col: int(count) for col, count in null_cols.items()}
        errors.append(f"Columns with null/missing values: {null_dict}")
    # check for dupe dates
    if df['datetime'].duplicated().any():
        dup_count = df['datetime'].duplicated().sum()
        dup_dates = df[df['datetime'].duplicated()]['datetime'].unique()  
        errors.append(f"Found {dup_count} duplicate date(s): {list(dup_dates)}")
    #print erros
    if errors:
        error_list = []
        for error in errors:
            error_list.append(f"- {error}")
        error_msg = "CSV validation failed:\n" + "\n".join(error_list)
        raise ValidationError(error_msg)
    # bulk_create Stock objects
    stock_objects = []
    for _, row in df.iterrows():
        stock_objects.append(
            Stock(
                ticker=ticker,
                date=row['datetime'].date(),
                open_price=row['open'],
                high_price=row['high'],
                low_price=row['low'],
                close_price=row['close'],
                volume=int(row['volume'])
            )
        )
    Stock.objects.bulk_create(stock_objects, ignore_conflicts=True)
    # Loop through created stocks to calculate moving average
    return {'ticker': ticker}