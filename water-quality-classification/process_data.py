"""
Script to process raw water quality data into cleaned dataset.
Run this script to generate cleaned_data.csv from raw data.
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from utils.preprocessing import load_raw_data, clean_data, save_cleaned_data

def main():
    """Process raw data into cleaned dataset."""
    # Define paths
    raw_data_path = project_root / "data" / "raw" / "water_quality.csv"
    processed_data_path = project_root / "data" / "processed" / "cleaned_data.csv"
    
    print(f"Loading raw data from: {raw_data_path}")
    df_raw = load_raw_data(str(raw_data_path))
    
    print(f"Cleaning data...")
    df_clean = clean_data(df_raw)
    
    print(f"Saving cleaned data to: {processed_data_path}")
    save_cleaned_data(df_clean, str(processed_data_path))
    
    print(f"✓ Data processing complete!")
    print(f"  Original records: {len(df_raw)}")
    print(f"  Cleaned records: {len(df_clean)}")

if __name__ == "__main__":
    main()
