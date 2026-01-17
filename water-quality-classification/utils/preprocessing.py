"""
Preprocessing utilities for water quality data.
Handles data cleaning, validation, and transformation.
"""

import pandas as pd
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def load_raw_data(file_path: str) -> pd.DataFrame:
    """
    Load raw water quality data from CSV file.
    
    Args:
        file_path: Path to the raw CSV file
        
    Returns:
        DataFrame containing water quality data
    """
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Loaded {len(df)} records from {file_path}")
        return df
    except FileNotFoundError:
        logger.error(f"File not found: {file_path}")
        raise
    except Exception as e:
        logger.error(f"Error loading data: {str(e)}")
        raise


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and validate water quality data.
    
    Removes rows with missing critical values and validates ranges.
    
    Args:
        df: Raw DataFrame
        
    Returns:
        Cleaned DataFrame
    """
    # Create a copy to avoid modifying original
    df_clean = df.copy()
    
    # Remove rows with missing critical parameters
    critical_params = ['pH', 'Turbidity', 'TDS', 'Nitrate', 'Chloride', 'Sulfate']
    df_clean = df_clean.dropna(subset=critical_params)
    
    # Remove rows with invalid pH (should be between 0 and 14)
    df_clean = df_clean[(df_clean['pH'] >= 0) & (df_clean['pH'] <= 14)]
    
    # Remove rows with negative values for parameters that can't be negative
    non_negative_params = ['Turbidity', 'Conductivity', 'TDS', 'Hardness', 
                          'Chloride', 'Sulfate', 'Nitrate']
    for param in non_negative_params:
        if param in df_clean.columns:
            df_clean = df_clean[df_clean[param] >= 0]
    
    logger.info(f"Cleaned data: {len(df_clean)} records remaining from {len(df)} original")
    return df_clean


def save_cleaned_data(df: pd.DataFrame, output_path: str) -> None:
    """
    Save cleaned data to CSV file.
    
    Args:
        df: Cleaned DataFrame
        output_path: Path to save the cleaned CSV file
    """
    try:
        df.to_csv(output_path, index=False)
        logger.info(f"Saved cleaned data to {output_path}")
    except Exception as e:
        logger.error(f"Error saving cleaned data: {str(e)}")
        raise


def validate_input_data(data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
    """
    Validate input data for API requests.
    
    Args:
        data: Dictionary containing water quality parameters
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    required_params = ['pH', 'Turbidity', 'Conductivity', 'TDS', 'Hardness', 
                      'Chloride', 'Sulfate', 'Nitrate', 'Temperature']
    
    # Check all required parameters are present
    missing_params = [param for param in required_params if param not in data]
    if missing_params:
        return False, f"Missing required parameters: {', '.join(missing_params)}"
    
    # Validate pH range
    if not (0 <= data['pH'] <= 14):
        return False, "pH must be between 0 and 14"
    
    # Validate non-negative parameters
    non_negative_params = ['Turbidity', 'Conductivity', 'TDS', 'Hardness', 
                          'Chloride', 'Sulfate', 'Nitrate']
    for param in non_negative_params:
        if data[param] < 0:
            return False, f"{param} cannot be negative"
    
    # Validate temperature (reasonable range: -10 to 50°C)
    if not (-10 <= data['Temperature'] <= 50):
        return False, "Temperature must be between -10 and 50°C"
    
    return True, None
