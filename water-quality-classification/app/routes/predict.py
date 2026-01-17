"""
Routes for water quality prediction.
"""

from flask import Blueprint, request, jsonify
from flasgger import swag_from
from app.middleware.auth import require_auth
from app.services.predictor import get_predictor
import logging

logger = logging.getLogger(__name__)

# Create Flask Blueprint
bp = Blueprint('predict', __name__)


@bp.route("/predict", methods=["PUT"])
@swag_from({
    'tags': ['Prediction'],
    'summary': 'Analyze Water Quality (Public)',
    'description': 'Predicts water drinkability based on physicochemical parameters. This endpoint is now public and does not require a token.',
    'security': [],
    'parameters': [
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'required': ['pH', 'Turbidity', 'Conductivity', 'TDS', 'Hardness', 'Chloride', 'Sulfate', 'Nitrate', 'Temperature'],
                'properties': {
                    'pH': {'type': 'number', 'example': 7.2},
                    'Turbidity': {'type': 'number', 'example': 2.5},
                    'Conductivity': {'type': 'number', 'example': 450.0},
                    'TDS': {'type': 'number', 'example': 320.0},
                    'Hardness': {'type': 'number', 'example': 180.0},
                    'Chloride': {'type': 'number', 'example': 120.0},
                    'Sulfate': {'type': 'number', 'example': 85.0},
                    'Nitrate': {'type': 'number', 'example': 15.0},
                    'Temperature': {'type': 'number', 'example': 22.5}
                }
            }
        }
    ],
    'responses': {
        200: {
            'description': 'Analysis complete',
            'schema': {
                'type': 'object',
                'properties': {
                    'prediction': {'type': 'string', 'example': 'Drinkable'},
                    'confidence': {'type': 'number', 'example': 0.95},
                    'failed_parameters': {'type': 'array', 'items': {'type': 'string'}}
                }
            }
        },
        400: {'description': 'Invalid input parameters'},
        401: {'description': 'Authentication failure'}
    }
})
def predict():
    """
    Predict water quality based on physicochemical parameters.
    
    Requires Authorization header with Bearer token.
    """
    try:
        json_data = request.get_json()
        
        if not json_data:
            return jsonify({"error": "No JSON data provided"}), 400
            
        # Initialize predictor
        predictor = get_predictor()
        
        # Make prediction
        prediction, confidence, failed_params = predictor.predict(json_data)
        
        # Add brand context if available (optional)
        brand_name = json_data.get('brand_name')
        
        return jsonify({
            "prediction": prediction,
            "confidence": confidence,
            "failed_parameters": failed_params,
            "brand_name": brand_name
        }), 200
        
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500


@bp.route("/predict-rules", methods=["GET"])
@swag_from({
    'tags': ['Prediction'],
    'summary': 'Get Prediction Rules',
    'description': 'Retrieve the rule-based logic used for water quality classification.',
    'responses': {
        200: {
            'description': 'Rules retrieved successfully',
            'schema': {'type': 'object'}
        }
    }
})
def get_rules():
    """Get information about the classification rules."""
    try:
        predictor = get_predictor()
        rules_info = predictor.get_rules_info()
        return jsonify(rules_info), 200
    except Exception as e:
        logger.error(f"Error getting rules: {str(e)}")
        return jsonify({"error": f"Failed to get rules: {str(e)}"}), 500