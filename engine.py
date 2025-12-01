import pandas as pd
from pathlib import Path
from typing import Dict

from .utils import setup_logger, save_json, ensure_dir, timestamp
from .schema import SchemaFixer
from .duplicates import DuplicateHandler
from .missing import MissingValueHandler
from .outliers import OutlierHandler
from .categorical import CategoricalCleaner
from .summary import ColumnSummary


class Engine:
    """
    Smart Data Cleaner Pipeline Orchestrator.
    Runs all data cleaning modules in sequence and produces:
    - cleaned_data.csv
    - data_quality_report.json
    - logs.txt
    """

    def __init__(self, file_path: str, output_dir: str = "output"):
        self.file_path = Path(file_path)
        self.output_dir = Path(output_dir)

        ensure_dir(self.output_dir)
        self.logger = setup_logger(self.output_dir)

        self.df = None
        self.report = {
            "input_file": str(self.file_path),
            "timestamp": timestamp(),
            "original_shape": {},
            "final_shape": {},
            "schema_corrections": {},
            "duplicate_rows": {},
            "duplicate_columns": {},
            "missing_values": {},
            "outliers": {},
            "categorical_fixes": {},
            "column_summary": {},
            "cleaning_steps": []
        }

    # -----------------------------------------------------------
    # STEP 0: LOAD DATA
    # -----------------------------------------------------------
    def load_data(self):
        """Load CSV, Excel, Parquet, or JSON."""
        self.logger.info("\n" + "=" * 60)
        self.logger.info("LOADING DATA")
        self.logger.info("=" * 60)

        ext = self.file_path.suffix.lower()

        try:
            if ext == ".csv":
                self.df = pd.read_csv(self.file_path)
            elif ext == ".json":
                self.df = pd.read_json(self.file_path)
            elif ext in [".xlsx", ".xls"]:
                self.df = pd.read_excel(self.file_path)
            elif ext == ".parquet":
                self.df = pd.read_parquet(self.file_path)
            else:
                raise ValueError(f"Unsupported format: {ext}")

            rows, cols = self.df.shape
            self.logger.info(f"✓ Loaded successfully → {rows} rows × {cols} columns")

            self.report["original_shape"] = {"rows": rows, "columns": cols}

        except Exception as e:
            self.logger.error(f"Failed to load data: {e}")
            raise

    # -----------------------------------------------------------
    # STEP 1: SCHEMA FIXES
    # -----------------------------------------------------------
    def fix_schema(self):
        fixer = SchemaFixer(self.df, self.logger)
        changes = fixer.fix_schema()

        self.report["schema_corrections"] = changes
        self.report["cleaning_steps"].append(
            {"step": "schema_fix", "changes": len(changes)}
        )

    # -----------------------------------------------------------
    # STEP 2–3: REMOVE DUPLICATES (ROWS & COLUMNS)
    # -----------------------------------------------------------
    def remove_duplicates(self):
        dup = DuplicateHandler(self.df, self.logger)

        row_summary = dup.remove_duplicate_rows()
        col_summary = dup.detect_duplicate_columns()

        self.df = dup.df

        self.report["duplicate_rows"] = row_summary
        self.report["duplicate_columns"] = col_summary
        self.report["cleaning_steps"].append({"step": "duplicates"})

    # -----------------------------------------------------------
    # STEP 4: HANDLE MISSING VALUES
    # -----------------------------------------------------------
    def fix_missing(self):
        mv = MissingValueHandler(self.df, self.logger)
        summary = mv.impute_missing()

        self.df = mv.df
        self.report["missing_values"] = summary
        self.report["cleaning_steps"].append({"step": "missing"})

    # -----------------------------------------------------------
    # STEP 5: OUTLIER HANDLING
    # -----------------------------------------------------------
    def fix_outliers(self):
        out = OutlierHandler(self.df, self.logger)
        summary = out.handle_outliers()

        self.df = out.df
        self.report["outliers"] = summary
        self.report["cleaning_steps"].append({"step": "outliers"})

    # -----------------------------------------------------------
    # STEP 6: CATEGORICAL CLEANING
    # -----------------------------------------------------------
    def fix_categorical(self):
        cc = CategoricalCleaner(self.df, self.logger)
        summary = cc.clean_categorical()

        self.df = cc.df
        self.report["categorical_fixes"] = summary
        self.report["cleaning_steps"].append({"step": "categorical"})

    # -----------------------------------------------------------
    # STEP 7: SUMMARY REPORT
    # -----------------------------------------------------------
    def generate_summary(self):
        cs = ColumnSummary(self.df)
        summary = cs.generate()

        self.report["column_summary"] = summary
        self.report["cleaning_steps"].append({"step": "summary"})

    # -----------------------------------------------------------
    # STEP 8: FINAL SAVE
    # -----------------------------------------------------------
    def save_outputs(self):
        cleaned_path = self.output_dir / "cleaned_data.csv"
        report_path = self.output_dir / "data_quality_report.json"

        self.df.to_csv(cleaned_path, index=False)
        save_json(report_path, self.report)

        rows, cols = self.df.shape
        self.report["final_shape"] = {"rows": rows, "columns": cols}

        self.logger.info("\n" + "=" * 60)
        self.logger.info("CLEANING COMPLETED")
        self.logger.info("=" * 60)

        self.logger.info(f"[OK] Cleaned file saved -> {cleaned_path}")
        self.logger.info(f"[OK] Report saved -> {report_path}")

    # -----------------------------------------------------------
    # MAIN RUN
    # -----------------------------------------------------------
    def run(self):
        self.load_data()
        self.fix_schema()
        self.remove_duplicates()
        self.fix_missing()
        self.fix_outliers()
        self.fix_categorical()
        self.generate_summary()
        self.save_outputs()
