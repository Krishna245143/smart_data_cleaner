import pandas as pd
from pathlib import Path
from typing import Dict


class SchemaFixer:
    """
    Handles schema detection and dtype correction for the DataFrame.
    """

    def __init__(self, df: pd.DataFrame, logger):
        self.df = df
        self.logger = logger

    @staticmethod
    def detect_column_type(col: pd.Series) -> str:
        """
        Detect intended type: numeric, datetime, categorical, text.
        """
        non_null = col.dropna()

        if len(non_null) == 0:
            return "unknown"

        # Try numeric
        try:
            pd.to_numeric(non_null)
            return "numeric"
        except:
            pass

        # Try datetime
        try:
            parsed = pd.to_datetime(non_null, errors="raise")
            if 1900 <= parsed.min().year <= 2100:
                return "datetime"
        except:
            pass

        # Low unique ratio → categorical
        unique_ratio = len(non_null.unique()) / len(non_null)
        if unique_ratio < 0.05 or len(non_null.unique()) < 50:
            return "categorical"

        return "text"

    def fix_schema(self) -> Dict:
        """
        Convert columns to their intended datatypes.
        Returns a summary dictionary.
        """
        self.logger.info("\n" + "=" * 60)
        self.logger.info("STEP 1: Schema Validation & Fixing")
        self.logger.info("=" * 60)

        corrections = {}

        for col in self.df.columns:
            current_dtype = str(self.df[col].dtype)
            detected_type = self.detect_column_type(self.df[col])

            self.logger.info(f"\nAnalyzing: '{col}'")
            self.logger.info(f"  Current dtype: {current_dtype}")
            self.logger.info(f"  Detected type: {detected_type}")

            # Convert numeric
            if detected_type == "numeric" and current_dtype == "object":
                self.df[col] = pd.to_numeric(self.df[col], errors="coerce")
                corrections[col] = {
                    "from": current_dtype,
                    "to": "numeric",
                    "reason": "Numeric values stored as strings"
                }
                self.logger.info("  ✓ Converted to numeric")

            # Convert datetime
            elif detected_type == "datetime" and current_dtype == "object":
                self.df[col] = pd.to_datetime(self.df[col], errors="coerce")
                corrections[col] = {
                    "from": current_dtype,
                    "to": "datetime",
                    "reason": "Date values stored as strings"
                }
                self.logger.info("  ✓ Converted to datetime")

        return corrections
