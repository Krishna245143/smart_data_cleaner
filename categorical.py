import pandas as pd
import re
from typing import Dict
from .schema import SchemaFixer


class CategoricalCleaner:
    """
    Standardize categorical/text columns:
    - Trim whitespace
    - Normalize case
    - Remove special characters
    - Fix inconsistent formatting
    """

    def __init__(self, df: pd.DataFrame, logger):
        self.df = df
        self.logger = logger
        self.schema_fixer = SchemaFixer(df, logger)

    @staticmethod
    def _normalize_text(value):
        """Return cleaned text for a single value."""
        if pd.isna(value):
            return value

        # Convert to string
        value = str(value)

        # Remove surrounding spaces
        value = value.strip()

        # Replace underscores/dashes with spaces
        value = value.replace("_", " ").replace("-", " ")

        # Remove unwanted characters (keep letters/numbers/spaces)
        value = re.sub(r"[^A-Za-z0-9 ]+", "", value)

        # Title case for readability
        value = value.title()

        # Collapse multiple spaces
        value = re.sub(r"\s+", " ", value)

        return value

    def clean_categorical(self) -> Dict:
        """
        Apply cleaning to all categorical or text-like columns.
        """

        self.logger.info("\n" + "=" * 60)
        self.logger.info("STEP 6: Categorical Column Standardization")
        self.logger.info("=" * 60)

        summary = {}
        columns = self.df.columns

        for col in columns:
            detected_type = self.schema_fixer.detect_column_type(self.df[col])

            if detected_type not in ["categorical", "text"]:
                continue

            self.logger.info(f"✓ Cleaning categorical/text column '{col}'")

            before_unique = len(self.df[col].unique())

            # Apply normalization
            self.df[col] = self.df[col].apply(self._normalize_text)

            after_unique = len(self.df[col].unique())

            summary[col] = {
                "before_unique_values": before_unique,
                "after_unique_values": after_unique,
                "reduction": before_unique - after_unique
            }

            self.logger.info(
                f"  Unique values: {before_unique} → {after_unique} "
                f"(reduced {before_unique - after_unique})"
            )

        return summary
