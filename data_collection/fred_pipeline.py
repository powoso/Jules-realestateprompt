from fredapi import Fred
import pandas as pd
from typing import Dict, List, Optional
import os

class FredDataPipeline:
    """
    A class to handle data fetching and preprocessing from the FRED API.
    """
    def __init__(self, api_key: str = None):
        """
        Initialize the pipeline with a FRED API key.
        If no key is provided, it tries to read from the FRED_API_KEY environment variable.
        """
        self.api_key = api_key or os.environ.get('FRED_API_KEY')
        if not self.api_key:
            raise ValueError("FRED API key not found. Please provide it or set FRED_API_KEY environment variable.")
        self.fred = Fred(api_key=self.api_key)

    def fetch_series(self, series_ids: List[str]) -> pd.DataFrame:
        """
        Fetches multiple series from FRED and aligns them by date.
        """
        data = {}
        for series_id in series_ids:
            try:
                # Fetch series as a pandas Series
                s = self.fred.get_series(series_id)
                data[series_id] = s
            except Exception as e:
                print(f"Error fetching {series_id}: {e}")

        if not data:
            return pd.DataFrame()

        # Combine into a DataFrame
        df = pd.DataFrame(data)

        # Resample to monthly frequency (end of month) and forward fill to handle different reporting frequencies
        # Some series like mortgage rates are weekly, others are monthly.
        df = df.resample('ME').last().ffill()

        return df

    def get_housing_market_data(self) -> pd.DataFrame:
        """
        Fetches a standard set of housing market indicators.
        - MORTGAGE30US: 30-Year Fixed Rate Mortgage Average in the United States
        - HOUST: Housing Starts: Total: New Privately Owned Housing Units Started
        - MSACSR: Monthly Supply of Houses in the United States
        - CSUSHPINSA: S&P/Case-Shiller U.S. National Home Price Index
        """
        series = ['MORTGAGE30US', 'HOUST', 'MSACSR', 'CSUSHPINSA']
        return self.fetch_series(series)
