"""
Water quality classification service using rule-based logic.
"""

from typing import Dict, List, Tuple
from utils.metrics import (
    get_rule_thresholds,
    get_failed_parameters,
    calculate_confidence_score
)
import logging

logger = logging.getLogger(__name__)


class WaterQualityPredictor:
    """
    Rule-based predictor for water quality classification.
    Uses fixed thresholds to determine if water is drinkable.
    """
    
    def __init__(self):
        """Initialize the predictor with rule thresholds."""
        self.rules = get_rule_thresholds()
        self.total_rules = len(self.rules)
        logger.info(f"Initialized predictor with {self.total_rules} rules")
    
    def predict(self, water_data: Dict[str, float]) -> Tuple[str, float, List[str]]:
        """
        Predict water quality classification.
        
        Args:
            water_data: Dictionary containing water quality parameters
            
        Returns:
            Tuple of (prediction, confidence, failed_parameters)
            - prediction: "Drinkable" or "Non-Drinkable"
            - confidence: Score between 0.0 and 1.0
            - failed_parameters: List of parameters that failed rules
        """
        # Get list of parameters that failed the quality rules
        failed_params = get_failed_parameters(water_data, self.rules)
        
        # Calculate confidence score based on rules passed
        confidence = calculate_confidence_score(failed_params, self.total_rules)
        
        # Determine prediction: Drinkable if all rules pass, Non-Drinkable otherwise
        if len(failed_params) == 0:
            prediction = "Drinkable"
        else:
            prediction = "Non-Drinkable"
        
        logger.info(
            f"Prediction: {prediction}, Confidence: {confidence}, "
            f"Failed params: {failed_params}"
        )
        
        return prediction, confidence, failed_params
    
    def get_rules_info(self) -> Dict:
        """
        Get information about the classification rules.
        
        Returns:
            Dictionary containing rule descriptions
        """
        return {
            "total_rules": self.total_rules,
            "rules": self.rules
        }


# Global predictor instance
_predictor_instance: WaterQualityPredictor = None


def get_predictor() -> WaterQualityPredictor:
    """
    Get or create the global predictor instance.
    
    Returns:
        WaterQualityPredictor instance
    """
    global _predictor_instance
    if _predictor_instance is None:
        _predictor_instance = WaterQualityPredictor()
    return _predictor_instance
