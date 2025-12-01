import pandas as pd
import numpy as np
from typing import Dict
from .schema import SchemaFixer


class MissingValueHandler:
    """
    Intelligent missing value imputation based on column type
    and distribution characteristics.
    """

    def __init__(self, df: pd.DataFrame, logger):
        self.df = df
        self.logger = logger
        self.schema_fixer = SchemaFixer(df, logger)

    def _calculate_skewness(self, col: pd.Series) -> float:
        try:
            return col.dropna().skew()
        except:
            return 0.0

    def _is_skewed(self, skew: float, threshold: float = 0.5) -> bool:
        return abs(skew) > threshold

    def impute_missing(self) -> Dict:
        """
        Impute missing values intelligently.
        Returns summary for report.
        """

        self.logger.info("\n" + "=" * 60)
        self.logger.info("STEP 4: Missing Value Imputation")
        self.logger.info("=" * 60)

        summary = {}

        for col in self.df.columns:
            missing_count = self.df[col].isnull().sum()

            if missing_count == 0:
                continue

            missing_pct = (missing_count / len(self.df)) * 100

            self.logger.info(f"\nColumn '{col}': missing {missing_count} ({missing_pct:.2f}%)")

            # High missing %, warn only
            if missing_pct > 40:
                self.logger.warning(f"⚠ Column '{col}' has very high missing values")
                summary[col] = {
                    "missing_count": int(missing_count),
                    "missing_percentage": round(missing_pct, 2),
                    "action": "none",
                    "reason": "High missing % - flagged for review"
                }
                continue

            detected_type = self.schema_fixer.detect_column_type(self.df[col])

            # NUMERIC
            if detected_type == "numeric":
                skew = self._calculate_skewness(self.df[col])

                if self._is_skewed(skew):
                    fill = self.df[col].median()
                    self.df[col].fillna(fill, inplace=True)
                    action = "median"
                    reason = f"Skewed distribution (skew={skew:.2f})"
                else:
                    fill = self.df[col].mean()
                    self.df[col].fillna(fill, inplace=True)
                    action = "mean"
                    reason = f"Symmetric distribution (skew={skew:.2f})"

                self.logger.info(f"✓ Filled numeric missing with {action.upper()} ({fill})")

                summary[col] = {
                    "missing_count": int(missing_count),
                    "missing_percentage": round(missing_pct, 2),
                    "action": f"{action}_imputation",
                    "fill_value": float(fill),
                    "reason": reason
                }

            # CATEGORICAL
            elif detected_type == "categorical":
                mode_val = self.df[col].mode()
                fill = mode_val.iloc[0] if len(mode_val) else "Unknown"
                self.df[col].fillna(fill, inplace=True)

                self.logger.info(f"✓ Filled categorical missing with MODE ('{fill}')")

                summary[col] = {
                    "missing_count": int(missing_count),
                    "missing_percentage": round(missing_pct, 2),
                    "action": "mode_imputation",
                    "fill_value": str(fill)
                }

            # DATETIME
            elif detected_type == "datetime":
                self.df[col].fillna(method="ffill", inplace=True)

                self.logger.info(f"✓ Forward-filled missing datetime values")

                summary[col] = {
                    "missing_count": int(missing_count),
                    "missing_percentage": round(missing_pct, 2),
                    "action": "forward_fill"
                }

            # TEXT
            else:
                self.df[col].fillna("Unknown", inplace=True)

                self.logger.info(f"✓ Filled text missing values with 'Unknown'")

                summary[col] = {
                    "missing_count": int(missing_count),
                    "missing_percentage": round(missing_pct, 2),
                    "action": "unknown_fill",
                    "fill_value": "Unknown"
                }

        return summary
