import pandas as pd
import numpy as np
import os
from data_collection.fred_pipeline import FredDataPipeline
from modeling.price_model import PriceDirectionModel

def get_mock_data():
    """Generates mock data if no API key is present."""
    dates = pd.date_range(start='2020-01-01', end='2023-12-01', freq='ME')
    data = {
        'MORTGAGE30US': np.random.uniform(2.5, 7.5, len(dates)),
        'HOUST': np.random.uniform(1200, 1800, len(dates)),
        'MSACSR': np.random.uniform(3.0, 9.0, len(dates)), # Months Supply
        'CSUSHPINSA': np.linspace(200, 320, len(dates)) + np.random.normal(0, 2, len(dates))
    }
    df = pd.DataFrame(data, index=dates)

    # Simulate a recent trend for demonstration
    # Making inventory rise and rates rise in the last few months to trigger "Bearish" or "Softening"
    df.iloc[-12:, df.columns.get_loc('MSACSR')] = np.linspace(4.0, 8.0, 12) # Rising inventory
    df.iloc[-6:, df.columns.get_loc('MORTGAGE30US')] = np.linspace(6.0, 7.5, 6) # Rising rates

    return df

def main():
    api_key = os.environ.get('FRED_API_KEY')

    print("--- Real Estate Prediction Market System ---")

    if api_key:
        print("FRED API Key found. Fetching real data...")
        try:
            pipeline = FredDataPipeline(api_key)
            df = pipeline.get_housing_market_data()
            print("Data fetched successfully.")
        except Exception as e:
            print(f"Error fetching data: {e}")
            return
    else:
        print("No FRED API Key found. Using mock data for demonstration.")
        df = get_mock_data()

    if df.empty:
        print("No data available to process.")
        return

    # Initialize Model
    model = PriceDirectionModel(df)

    # Feature Engineering
    model.prepare_features()

    # Get Prediction
    prediction = model.predict_direction()
    metrics = model.get_latest_metrics()

    print("\n--- Latest Market Snapshot ---")
    for key, value in metrics.items():
        print(f"{key}: {value}")

    print("\n--- Market Outlook ---")
    print(prediction)

if __name__ == "__main__":
    main()
