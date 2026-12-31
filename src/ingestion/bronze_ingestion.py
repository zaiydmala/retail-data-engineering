# Import required libraries
import pandas as pd
import os
import logging


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# Define expected source columns
REQUIRED_COLUMNS = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country"
]


# Define reusable Bronze ingestion function
def ingest_retail_data(source_path, destination_path):

    # Create a temporary file for safe writing
    temp_path = destination_path + ".tmp"

    try:
        # Check whether the source file exists
        if not os.path.isfile(source_path):
            raise FileNotFoundError(f"Source file not found: {source_path}")

        # Check whether the source file is empty
        if os.path.getsize(source_path) == 0:
            raise ValueError("Source file is empty!")

        # Read the original Excel dataset
        data = pd.read_excel(source_path)

        # Check whether the dataset contains records
        if data.empty:
            raise ValueError("Dataset contains no records!")

        # Validate required columns
        missing_columns = set(REQUIRED_COLUMNS) - set(data.columns)

        if missing_columns:
            raise ValueError(f"Missing columns: {missing_columns}")

        # Standardize columns containing mixed data types
        data["Invoice"] = data["Invoice"].astype("string")
        data["StockCode"] = data["StockCode"].astype("string")
        data["Description"] = data["Description"].astype("string")

        # Create destination directory if necessary
        os.makedirs(os.path.dirname(destination_path), exist_ok=True)

        # Save data to a temporary Parquet file
        data.to_parquet(temp_path, index=False)

        # Read temporary file to validate the saved data
        saved_data = pd.read_parquet(temp_path)

        # Validate record count
        if len(data) != len(saved_data):
            raise ValueError("Record count validation failed!")

        # Validate column names
        if list(data.columns) != list(saved_data.columns):
            raise ValueError("Column validation failed!")

        # Replace previous output only after validation succeeds
        os.replace(temp_path, destination_path)

        # Log successful ingestion
        logging.info("Bronze ingestion successful")
        logging.info("Records ingested: %s", len(saved_data))
        logging.info("Destination: %s", destination_path)

        # Return ingested data
        return saved_data

    except Exception:
        # Log ingestion failure with error details
        logging.exception("Bronze ingestion failed")

        # Remove temporary file if it exists
        if os.path.exists(temp_path):
            os.remove(temp_path)

        # Pass the error back to the caller
        raise