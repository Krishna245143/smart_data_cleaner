import pandas as pd
from typing import Dict


class DuplicateHandler:
    """
    Handles:
    - Duplicate row detection and removal
    - Duplicate column detection (columns with identical values)
    """

    def __init__(self, df: pd.DataFrame, logger):
        self.df = df
        self.logger = logger

    def remove_duplicate_rows(self) -> Dict:
        """Detect and drop duplicate rows."""

        self.logger.info("\n" + "=" * 60)
        self.logger.info("STEP 2: Duplicate Row Detection")
        self.logger.info("=" * 60)

        initial_rows = len(self.df)
        dup_count = self.df.duplicated().sum()

        if dup_count > 0:
            self.df.drop_duplicates(inplace=True)
            removed = initial_rows - len(self.df)

            self.logger.info(f"✓ Found {dup_count} duplicate rows")
            self.logger.info(f"✓ Removed {removed} duplicate rows")

            return {
                "found": int(dup_count),
                "removed": int(removed),
                "reason": "Exact duplicate rows removed"
            }

        self.logger.info("✓ No duplicate rows found")
        return {"found": 0, "removed": 0}

    def detect_duplicate_columns(self) -> Dict:
        """
        Detect duplicate columns (same values but different names).
        Example:
            col_a == col_b → drop col_b
        """

        self.logger.info("\n" + "=" * 60)
        self.logger.info("STEP 3: Duplicate Column Detection")
        self.logger.info("=" * 60)

        dup_cols = []
        cols = list(self.df.columns)

        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                col1, col2 = cols[i], cols[j]

                # Compare columns element-wise
                try:
                    if self.df[col1].equals(self.df[col2]):
                        dup_cols.append(col2)
                except:
                    pass

        if dup_cols:
            self.df.drop(columns=dup_cols, inplace=True)
            self.logger.info(f"✓ Removed duplicate columns: {dup_cols}")

            return {
                "duplicate_columns": dup_cols,
                "reason": "These columns contain identical values"
            }

        self.logger.info("✓ No duplicate columns found")
        return {"duplicate_columns": []}
