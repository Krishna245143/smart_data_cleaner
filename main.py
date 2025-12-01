import argparse
from cleaner.engine import Engine


def parse_args():
    parser = argparse.ArgumentParser(
        description="Smart Data Cleaner - Automated Data Cleaning Tool"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to the input CSV/Excel/JSON/Parquet file"
    )

    parser.add_argument(
        "--output",
        default="output",
        help="Folder where cleaned_data.csv and report will be saved"
    )

    return parser.parse_args()


def main():
    args = parse_args()

    cleaner = Engine(file_path=args.file, output_dir=args.output)
    cleaner.run()


if __name__ == "__main__":
    main()
