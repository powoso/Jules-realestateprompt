# Real Estate Prediction Market System

This system builds a data pipeline and predictive model for real estate markets, focusing on answering prediction market questions like "Will median home prices exceed $Y?" or "Will mortgage rates drop?".

## Components

1.  **Data Collection (`data_collection/`)**:
    -   Connects to the FRED API (Federal Reserve Economic Data).
    -   Fetches key housing indicators:
        -   Mortgage Rates (30-Year Fixed)
        -   Housing Starts
        -   Inventory (Monthly Supply)
        -   Case-Shiller Home Price Index

2.  **Modeling (`modeling/`)**:
    -   Implements an inventory-based price direction model.
    -   Uses year-over-year changes in inventory and month-over-month changes in rates to predict short-term price movements (Bullish, Bearish, Neutral).

3.  **Main Entry Point (`main.py`)**:
    -   Orchestrates the data fetching and prediction.
    -   Provides a mock data mode for demonstration without an API key.

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Get a FRED API Key**:
    -   Register at [https://fred.stlouisfed.org/docs/api/api_key.html](https://fred.stlouisfed.org/docs/api/api_key.html).
    -   The key is free.

## Usage

### With Real Data (Recommended)
Set your API key as an environment variable and run the script:

```bash
export FRED_API_KEY="your_api_key_here"
python main.py
```

### With Mock Data (Demo Mode)
Simply run the script. It will detect the missing API key and generate synthetic market data to demonstrate the model's logic.

```bash
python main.py
```

## Model Logic (Simplified)

The current heuristic model predicts price direction based on:
-   **Inventory Trends**: Rising inventory (>10% YoY) is a leading indicator of price softening.
-   **Rate Trends**: Rising mortgage rates reduce affordability and demand.

Example:
-   *Scenario*: Inventory is up 15% YoY and rates are up 0.5% MoM.
-   *Prediction*: **Bearish**.
