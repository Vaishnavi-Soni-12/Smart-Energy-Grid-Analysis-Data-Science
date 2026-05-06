import csv
import os

import numpy as np
import pandas as pd


def _detect_delimiter(path, sample_size=4096):
    """Detect the most likely delimiter for a delimited text file."""
    with open(path, 'r', encoding='utf-8', errors='ignore', newline='') as handle:
        sample = handle.read(sample_size)

    if not sample:
        return ','

    try:
        return csv.Sniffer().sniff(sample, delimiters=',;\t|').delimiter
    except csv.Error:
        first_line = sample.splitlines()[0]
        counts = {
            ',': first_line.count(','),
            ';': first_line.count(';'),
            '\t': first_line.count('\t'),
            '|': first_line.count('|'),
        }
        return max(counts, key=counts.get) if max(counts.values()) else ','


def _read_delimited(path):
    """Read a delimited data file using a detected separator."""
    return pd.read_csv(path, sep=_detect_delimiter(path), low_memory=False)


def load_data(path):
    """Load dataset from CSV; if missing, try to read data.txt and convert to CSV.

    Args:
        path (str): target CSV path (e.g. 'data/dataset.csv')

    Returns:
        pd.DataFrame: loaded dataframe
    """
    # If CSV already exists, read and return it
    if os.path.exists(path):
        return _read_delimited(path)

    # Otherwise, try to find a TXT file in the same folder and convert it
    txt_path = os.path.join(os.path.dirname(path), 'data.txt')
    if os.path.exists(txt_path):
        df = _read_delimited(txt_path)
        # Save as CSV for future runs (use comma delimiter)
        try:
            df.to_csv(path, index=False)
        except Exception:
            # If saving fails, continue and just return the dataframe
            pass
        return df

    raise FileNotFoundError(f"No dataset found at {path} or {txt_path}")

def clean_data(df):
    """Clean raw dataframe.

    Steps:
    - Replace '?' with NaN
    - Drop rows with NaNs
    - Combine `Date` and `Time` into `datetime` and parse
    - Convert remaining columns to numeric where possible
    """
    df.replace('?', np.nan, inplace=True)
    # Track before/after sizes via attributes if needed
    df_before_rows = df.shape[0]
    df.dropna(inplace=True)
    df_after_rows = df.shape[0]

    # Normalize column names: replace spaces with underscores and strip
    renamed = {c: c.strip().replace(' ', '_') for c in df.columns}
    df.rename(columns=renamed, inplace=True)

    # Further standardize columns by removing punctuation and lowercasing
    def _clean_col_name(c):
        import re
        s = re.sub(r"[^0-9a-zA-Z]", "", c).lower()
        return s

    cleaned_map = {col: _clean_col_name(col) for col in df.columns}

    # helper to find a column by token set
    def _find_col(tokens):
        tokens = [t.lower() for t in tokens]
        for col, cleaned in cleaned_map.items():
            if all(t in cleaned for t in tokens):
                return col
        return None

    # map common expected columns to canonical names used in code
    mapping = {}
    # Global active power
    c = _find_col(['global', 'active', 'power'])
    if c:
        mapping[c] = 'Global_active_power'
    # Voltage
    c = _find_col(['voltage'])
    if c:
        mapping[c] = 'Voltage'
    # Sub metering
    c = _find_col(['sub', 'metering', '1']) or _find_col(['submetering', '1'])
    if c:
        mapping[c] = 'Sub_metering_1'
    c = _find_col(['sub', 'metering', '2']) or _find_col(['submetering', '2'])
    if c:
        mapping[c] = 'Sub_metering_2'
    c = _find_col(['sub', 'metering', '3']) or _find_col(['submetering', '3'])
    if c:
        mapping[c] = 'Sub_metering_3'

    if mapping:
        df.rename(columns=mapping, inplace=True)

    # Create datetime column
    if 'Date' in df.columns and 'Time' in df.columns:
        datetime_series = df['Date'].astype(str) + ' ' + df['Time'].astype(str)
        try:
            df['datetime'] = pd.to_datetime(datetime_series, format='%d/%m/%Y %H:%M:%S')
        except ValueError:
            df['datetime'] = pd.to_datetime(datetime_series, dayfirst=True)
    elif 'datetime' not in df.columns:
        # try parsing an existing datetime-like column
        df['datetime'] = pd.to_datetime(df.index)

    # Convert numeric columns safely
    non_numeric = ['Date', 'Time', 'datetime']
    numeric_cols = [c for c in df.columns if c not in non_numeric]
    for c in numeric_cols:
        try:
            df[c] = pd.to_numeric(df[c], errors='coerce')
        except Exception:
            pass

    # Drop any rows that became NA during conversion
    df.dropna(inplace=True)

    # attach cleaning summary
    df.attrs['cleaning_summary'] = {
        'rows_before': int(df_before_rows),
        'rows_after': int(df_after_rows),
        'rows_removed': int(df_before_rows - df_after_rows)
    }
    return df

def transform(df):
    """Set index to datetime and add time-based columns."""
    if 'datetime' in df.columns:
        df.set_index('datetime', inplace=True)
    else:
        df.index = pd.to_datetime(df.index)

    df.index = pd.to_datetime(df.index)
    df['hour'] = df.index.hour
    df['day'] = df.index.day
    df['date'] = df.index.date
    return df

def feature_engineering(df):
    """Add derived metrics.

    Formulas:
    - total_consumption = Sub_metering_1 + Sub_metering_2 + Sub_metering_3
    - z_score = (x - mean(x)) / std(x)
    - moving_avg = rolling_mean(Global_active_power, window=50)
    - deviation = |Global_active_power - moving_avg|
    - surge = positive difference: max(diff, 0)
    """
    # total consumption
    if {'Sub_metering_1', 'Sub_metering_2', 'Sub_metering_3'}.issubset(df.columns):
        df['total_consumption'] = df['Sub_metering_1'] + df['Sub_metering_2'] + df['Sub_metering_3']
    else:
        df['total_consumption'] = np.nan

    # central metrics
    if 'Global_active_power' in df.columns:
        gap = df['Global_active_power']
        df['z_score'] = (gap - gap.mean()) / gap.std(ddof=0)
        df['moving_avg'] = gap.rolling(window=50, min_periods=1).mean()
        df['deviation'] = (gap - df['moving_avg']).abs()
        df['surge'] = gap.diff().fillna(0).apply(lambda x: x if x > 0 else 0)
        # mark outliers
        df['is_outlier'] = df['z_score'].abs() > 2
    else:
        df['z_score'] = np.nan
        df['moving_avg'] = np.nan
        df['deviation'] = np.nan
        df['surge'] = np.nan
        df['is_outlier'] = False

    return df


def cleaning_summary(df):
    """Return cleaning summary attached to dataframe by `clean_data`."""
    return df.attrs.get('cleaning_summary', {})


def aggregate_hourly(df):
    """Return hourly aggregated metrics."""
    if 'Global_active_power' not in df.columns:
        return pd.DataFrame()
    agg = df['Global_active_power'].resample('h').agg(['mean', 'max', 'sum'])
    return agg


def rank_hours(df, top_n=5):
    """Rank hours by average consumption and return top_n rows."""
    if 'Global_active_power' not in df.columns:
        return pd.DataFrame()
    hourly = df.groupby('hour')['Global_active_power'].mean().sort_values(ascending=False)
    return hourly.head(top_n)


def detect_outliers(df, z_thresh=2.0):
    """Return dataframe of outliers where |z_score| > z_thresh."""
    if 'z_score' not in df.columns:
        return df.iloc[0:0]
    return df[df['z_score'].abs() > z_thresh]
