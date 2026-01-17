"""
Metrics and evaluation utilities for water quality classification.
"""

from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


def calculate_confidence_score(failed_parameters: List[str], total_rules: int) -> float:
    """
    Calculate confidence score based on number of rules satisfied.
    
    Confidence = (total_rules - failed_count) / total_rules
    
    Args:
        failed_parameters: List of parameter names that failed validation
        total_rules: Total number of rules checked
        
    Returns:
        Confidence score between 0.0 and 1.0
    """
    if total_rules == 0:
        return 0.0
    
    passed_rules = total_rules - len(failed_parameters)
    confidence = passed_rules / total_rules
    
    # Round to 2 decimal places
    return round(confidence, 2)


def get_rule_thresholds() -> Dict[str, Dict[str, Any]]:
    """
    Get the rule-based thresholds for water quality classification.
    
    Returns:
        Dictionary mapping parameter names to their threshold rules
    """
    return {
        'pH': {
            'min': 6.5,
            'max': 8.5,
            'description': 'pH must be between 6.5 and 8.5'
        },
        'Turbidity': {
            'max': 5.0,
            'description': 'Turbidity must be <= 5 NTU'
        },
        'TDS': {
            'max': 500.0,
            'description': 'TDS must be <= 500 mg/L'
        },
        'Nitrate': {
            'max': 50.0,
            'description': 'Nitrate must be <= 50 mg/L'
        },
        'Chloride': {
            'max': 250.0,
            'description': 'Chloride must be <= 250 mg/L'
        },
        'Sulfate': {
            'max': 250.0,
            'description': 'Sulfate must be <= 250 mg/L'
        }
    }


def evaluate_parameter(parameter_name: str, value: float, thresholds: Dict[str, Any]) -> bool:
    """
    Evaluate if a single parameter meets the quality threshold.
    
    Args:
        parameter_name: Name of the parameter
        value: Parameter value to check
        thresholds: Threshold rules for the parameter
        
    Returns:
        True if parameter passes, False otherwise
    """
    if parameter_name == 'pH':
        return thresholds['min'] <= value <= thresholds['max']
    else:
        return value <= thresholds['max']


def get_failed_parameters(data: Dict[str, float], rules: Dict[str, Dict[str, Any]]) -> List[str]:
    """
    Get list of parameters that failed the quality rules.
    
    Args:
        data: Dictionary of parameter values
        rules: Dictionary of rule thresholds
        
    Returns:
        List of parameter names that failed
    """
    failed = []
    
    for param_name, thresholds in rules.items():
        if param_name in data:
            if not evaluate_parameter(param_name, data[param_name], thresholds):
                failed.append(param_name)
    
    return failed
