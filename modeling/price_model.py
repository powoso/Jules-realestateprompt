import pandas as pd
import numpy as np

class PriceDirectionModel:
    """
    A simple logic-based model to predict housing price direction based on inventory and mortgage rates.
    """
    def __init__(self, data: pd.DataFrame):
        """
        Initialize the model with a DataFrame containing housing market data.
        """
        self.data = data.copy()

    def prepare_features(self):
        """
        Calculates necessary features for the prediction.
        """
        # Calculate Year-Over-Year (YoY) change for Inventory (MSACSR)
        if 'MSACSR' in self.data.columns:
            self.data['Inventory_YoY_Change'] = self.data['MSACSR'].pct_change(periods=12)

        # Calculate Month-Over-Month (MoM) change for Mortgage Rates (MORTGAGE30US)
        if 'MORTGAGE30US' in self.data.columns:
            self.data['Rate_MoM_Change'] = self.data['MORTGAGE30US'].diff()

        # Calculate YoY change for Home Price Index (CSUSHPINSA) - this is our target proxy
        if 'CSUSHPINSA' in self.data.columns:
            self.data['Price_YoY_Change'] = self.data['CSUSHPINSA'].pct_change(periods=12)

    def predict_direction(self, horizon_months: int = 6) -> str:
        """
        Predicts the direction of home prices based on the most recent data.
        Returns a string description of the outlook.
        """
        if self.data.empty:
            return "No data available for prediction."

        latest = self.data.iloc[-1]

        inventory_trend = latest.get('Inventory_YoY_Change', 0)
        rate_trend = latest.get('Rate_MoM_Change', 0)

        # Simple Logic Heuristic
        # 1. Rising Inventory (> 10% YoY) + Rising Rates (> 0.1% MoM) -> Bearish
        # 2. Falling Inventory (< -5% YoY) + Stable/Falling Rates -> Bullish
        # 3. Else -> Neutral/Mixed

        prediction = "Neutral"
        rationale = []

        if inventory_trend > 0.10:
            rationale.append(f"Inventory is up significantly ({inventory_trend:.1%}) YoY.")
            if rate_trend > 0.1:
                prediction = "Bearish"
                rationale.append(f"Mortgage rates are rising (+{rate_trend:.2f}% MoM).")
            else:
                prediction = "Softening"
                rationale.append("High inventory usually precedes price softening.")

        elif inventory_trend < -0.05:
            rationale.append(f"Inventory is tight ({inventory_trend:.1%}) YoY.")
            if rate_trend <= 0:
                prediction = "Bullish"
                rationale.append("Rates are stable or falling.")
            else:
                prediction = "Moderately Bullish"
                rationale.append(f"Tight supply supports prices despite rate volatility ({rate_trend:.2f}% MoM).")
        else:
            rationale.append(f"Inventory is relatively stable ({inventory_trend:.1%}) YoY.")

        return f"Prediction: {prediction}. Rationale: {' '.join(rationale)}"

    def get_latest_metrics(self) -> dict:
        """Returns the most recent metrics for display."""
        if self.data.empty:
            return {}
        latest = self.data.iloc[-1]
        return {
            "Date": latest.name.strftime('%Y-%m-%d'),
            "30Y Fixed Rate": f"{latest.get('MORTGAGE30US', 0):.2f}%",
            "Housing Starts": f"{latest.get('HOUST', 0):.0f}k",
            "Months Supply": f"{latest.get('MSACSR', 0):.1f}",
            "Case-Shiller Index": f"{latest.get('CSUSHPINSA', 0):.1f}"
        }
