import numpy as np
import pandas as pd
from typing import Dict


class OutlierHandler:
    """
    Detect and handle outliers using the IQR method.
    - Mild outliers → cap to boundary
    - Extreme outliers → remove row
    """

    def __init__(self, df: pd.DataFrame, logger):
        self.df = df
        self.logger = logger

    def _reason(self, action: str, mild: int, extreme: int) -> str:
        if action == "removed":
            return f"Removed {extreme} extreme outliers (>3*IQR)"
        elif action == "capped":
            return f"Capped {mild} mild outliers (1.5–3*IQR)"
        return "No outliers detected"

    def handle_outliers(self) -> Dict:
        """
        Detect and handle outliers across all numeric columns.
        Returns structured summary.
        """

        self.logger.info("\n" + "=" * 60)
        self.logger.info("STEP 5: Outlier Detection & Handling")
        self.logger.info("=" * 60)

        summary = {}

        numeric_cols = self.df.select_dtypes(include=[np.number]).columns

        for col in numeric_cols:
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1

            if IQR == 0:
                continue

            lower = Q1 - 1.5 * IQR
            upper = Q3 + 1.5 * IQR

            extreme_lower = Q1 - 3 * IQR
            extreme_upper = Q3 + 3 * IQR

            mild_mask = ((self.df[col] < lower) & (self.df[col] >= extreme_lower)) | \
                        ((self.df[col] > upper) & (self.df[col] <= extreme_upper))

            extreme_mask = (self.df[col] < extreme_lower) | (self.df[col] > extreme_upper)

            mild = mild_mask.sum()
            extreme = extreme_mask.sum()

            if mild == 0 and extreme == 0:
                continue

            self.logger.info(f"\nColumn '{col}':")
            self.logger.info(f"  IQR = {IQR:.2f}")
            self.logger.info(f"  Mild outliers = {mild}")
            self.logger.info(f"  Extreme outliers = {extreme}")

            action = "none"

            # Remove extreme outliers
            if extreme > 0:
                before = len(self.df)
                self.df = self.df[~extreme_mask]
                removed = before - len(self.df)
                self.logger.info(f"  ✓ Removed {removed} extreme outliers")
                action = "removed"

            # Cap mild outliers only if no extreme found
            if mild > 0 and extreme == 0:
                self.df.loc[self.df[col] < lower, col] = lower
                self.df.loc[self.df[col] > upper, col] = upper
                self.logger.info(f"  ✓ Capped {mild} mild outliers")
                action = "capped"

            summary[col] = {
                "mild_outliers": int(mild),
                "extreme_outliers": int(extreme),
                "IQR": float(IQR),
                "lower_bound": float(lower),
                "upper_bound": float(upper),
                "action": action,
                "reason": self._reason(action, mild, extreme)
            }

        return summary
