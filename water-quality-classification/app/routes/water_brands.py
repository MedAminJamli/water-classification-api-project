"""
Routes for water brand management.
"""

from flask import Blueprint, request, jsonify
from flasgger import swag_from
from app.middleware.auth import require_auth, require_expert, optional_auth
from app.models.water_brand import get_water_brand_store, WaterBrand
from app.schemas.water_input import WaterBrandInputSchema
from marshmallow import ValidationError
import logging

logger = logging.getLogger(__name__)

# Create Flask Blueprint
bp = Blueprint('water_brands', __name__)


@bp.route("/water-brands", methods=["POST"])
@require_expert
@swag_from({
    'tags': ['Water Brands'],
    'summary': 'Register a New Water Brand (Expert Only)',
    'description': 'Create a new water brand entry with detailed physicochemical characteristics. \n- **Auth**: Requires a valid Expert JWT token. \n- **Persistence**: Data is saved to both the JSON cache and the processed CSV database.',
    'security': [{'Bearer': []}],
    'parameters': [
        {
            'name': 'Authorization',
            'in': 'header',
            'type': 'string',
            'required': True,
            'description': 'Bearer <token>'
        },
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'required': ['brand_name', 'pH', 'turbidity', 'conductivity', 'TDS', 'hardness', 'chloride', 'sulfate', 'nitrate', 'temperature'],
                'properties': {
                    'brand_name': {'type': 'string', 'description': 'Unique name of the brand', 'example': 'Sidi Ali Premium'},
                    'pH': {'type': 'number', 'example': 7.5},
                    'turbidity': {'type': 'number', 'example': 0.1},
                    'conductivity': {'type': 'number', 'example': 400.0},
                    'TDS': {'type': 'number', 'example': 350.0},
                    'hardness': {'type': 'number', 'example': 150.0},
                    'chloride': {'type': 'number', 'example': 45.0},
                    'sulfate': {'type': 'number', 'example': 30.0},
                    'nitrate': {'type': 'number', 'example': 5.0},
                    'temperature': {'type': 'number', 'example': 18.0},
                    'water_type': {'type': 'string', 'example': 'Mineral'},
                    'company': {'type': 'string', 'example': 'Oulmes Group'},
                    'source_location': {'type': 'string', 'example': 'Middle Atlas'},
                    'region': {'type': 'string', 'example': 'Fez-Meknes'}
                }
            }
        }
    ],
    'responses': {
        201: {
            'description': 'Registration successful',
            'schema': {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string'},
                    'brand': {'type': 'object'}
                }
            }
        },
        400: {'description': 'Malformed request or validation failure'},
        403: {'description': 'Forbidden: Expert privileges required'},
        409: {'description': 'Conflict: Brand name already exists'}
    }
})
def add_water_brand():
    """
    Add a new water brand (Expert only).
    
    Requires expert authentication token in Authorization header.
    """
    try:
        json_data = request.get_json()
        
        if not json_data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        # Validate input
        try:
            validated_data = WaterBrandInputSchema().load(json_data)
        except ValidationError as err:
            return jsonify({"error": "Validation failed", "details": err.messages}), 400
        
        # Create water brand
        brand = WaterBrand(
            brand_name=validated_data['brand_name'],
            pH=validated_data['pH'],
            turbidity=validated_data['turbidity'],
            conductivity=validated_data['conductivity'],
            tds=validated_data['TDS'],
            hardness=validated_data['hardness'],
            chloride=validated_data['chloride'],
            sulfate=validated_data['sulfate'],
            nitrate=validated_data['nitrate'],
            temperature=validated_data['temperature'],
            water_type=validated_data.get('water_type'),
            company=validated_data.get('company'),
            source_location=validated_data.get('source_location'),
            region=validated_data.get('region')
        )
        
        # Add to store
        store = get_water_brand_store()
        if not store.add_brand(brand):
            return jsonify({"error": "Brand name already exists"}), 409
        
        return jsonify({
            "message": "Water brand added successfully",
            "brand": brand.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Error adding water brand: {str(e)}")
        return jsonify({"error": f"Failed to add water brand: {str(e)}"}), 500


@bp.route("/water-brands/<brand_name>", methods=["GET"])
@optional_auth
@swag_from({
    'tags': ['Water Brands'],
    'summary': 'Get water brand by name',
    'description': 'Retrieve water brand information by name. Available to all users.',
    'parameters': [
        {
            'name': 'brand_name',
            'in': 'path',
            'type': 'string',
            'required': True,
            'description': 'Name of the water brand'
        }
    ],
    'responses': {
        200: {
            'description': 'Water brand found',
            'schema': {'type': 'object'}
        },
        404: {'description': 'Water brand not found'}
    }
})
def get_water_brand_by_name(brand_name: str):
    """
    Get water brand by name (available to all users).
    """
    try:
        store = get_water_brand_store()
        brand = store.get_brand_by_name(brand_name)
        
        if not brand:
            return jsonify({"error": f"Water brand '{brand_name}' not found"}), 404
        
        return jsonify(brand.to_dict()), 200
        
    except Exception as e:
        logger.error(f"Error getting water brand: {str(e)}")
        return jsonify({"error": f"Failed to get water brand: {str(e)}"}), 500


@bp.route("/water-brands/search", methods=["GET"])
@optional_auth
@swag_from({
    'tags': ['Water Brands'],
    'summary': 'Search water brands by characteristic',
    'description': 'Search water brands by any characteristic (pH, nitrate, etc.). Available to all users.',
    'parameters': [
        {
            'name': 'characteristic',
            'in': 'query',
            'type': 'string',
            'required': True,
            'enum': ['pH', 'turbidity', 'conductivity', 'TDS', 'hardness', 'chloride', 'sulfate', 'nitrate', 'temperature'],
            'description': 'Characteristic to search by'
        },
        {
            'name': 'value',
            'in': 'query',
            'type': 'number',
            'required': True,
            'description': 'Value to search for'
        },
        {
            'name': 'operator',
            'in': 'query',
            'type': 'string',
            'enum': ['eq', 'gt', 'lt', 'gte', 'lte'],
            'default': 'eq',
            'description': 'Comparison operator: eq (equals), gt (greater than), lt (less than), gte (greater or equal), lte (less or equal)'
        }
    ],
    'responses': {
        200: {
            'description': 'Search results',
            'schema': {
                'type': 'object',
                'properties': {
                    'count': {'type': 'integer'},
                    'results': {'type': 'array', 'items': {'type': 'object'}}
                }
            }
        },
        400: {'description': 'Invalid parameters'}
    }
})
def search_water_brands():
    """
    Search water brands by characteristic (available to all users).
    
    Query parameters:
        - characteristic: pH, turbidity, conductivity, TDS, hardness, chloride, sulfate, nitrate, temperature
        - value: Numeric value to search for
        - operator: eq, gt, lt, gte, lte (default: eq)
    """
    try:
        characteristic = request.args.get('characteristic')
        value_str = request.args.get('value')
        operator = request.args.get('operator', 'eq')
        
        if not characteristic or not value_str:
            return jsonify({"error": "characteristic and value parameters are required"}), 400
        
        try:
            value = float(value_str)
        except ValueError:
            return jsonify({"error": "value must be a number"}), 400
        
        if operator not in ['eq', 'gt', 'lt', 'gte', 'lte']:
            return jsonify({"error": "operator must be one of: eq, gt, lt, gte, lte"}), 400
        
        store = get_water_brand_store()
        results = store.search_by_characteristic(characteristic, value, operator)
        
        return jsonify({
            "count": len(results),
            "results": [brand.to_dict() for brand in results]
        }), 200
        
    except Exception as e:
        logger.error(f"Error searching water brands: {str(e)}")
        return jsonify({"error": f"Search failed: {str(e)}"}), 500


@bp.route("/water-brands", methods=["GET"])
@optional_auth
@swag_from({
    'tags': ['Water Brands'],
    'summary': 'Get all water brands',
    'description': 'Retrieve a list of all available water brands. Available to all users.',
    'responses': {
        200: {
            'description': 'List of water brands',
            'schema': {
                'type': 'array',
                'items': {'type': 'object'}
            }
        }
    }
})
def get_all_water_brands():
    """
    Get all water brands (available to all users).
    """
    try:
        store = get_water_brand_store()
        brands = store.get_all_brands()
        return jsonify([brand.to_dict() for brand in brands]), 200
    except Exception as e:
        logger.error(f"Error getting water brands: {str(e)}")
        return jsonify({"error": f"Failed to get water brands: {str(e)}"}), 500


@bp.route("/water-brands/<brand_name>", methods=["PUT"])
@require_expert
@swag_from({
    'tags': ['Water Brands'],
    'summary': 'Update water brand (Expert only)',
    'description': 'Update an existing water brand measurements. Requires expert authentication.',
    'security': [{'Bearer': []}],
    'parameters': [
        {
            'name': 'brand_name',
            'in': 'path',
            'type': 'string',
            'required': True,
            'description': 'Name of the water brand to update'
        },
        {
            'name': 'body',
            'in': 'body',
            'required': True,
            'schema': {
                'type': 'object',
                'properties': {
                    'pH': {'type': 'number'},
                    'turbidity': {'type': 'number'},
                    'conductivity': {'type': 'number'},
                    'TDS': {'type': 'number'},
                    'hardness': {'type': 'number'},
                    'chloride': {'type': 'number'},
                    'sulfate': {'type': 'number'},
                    'nitrate': {'type': 'number'},
                    'temperature': {'type': 'number'},
                    'water_type': {'type': 'string'},
                    'company': {'type': 'string'},
                    'source_location': {'type': 'string'},
                    'region': {'type': 'string'}
                }
            }
        }
    ],
    'responses': {
        200: {'description': 'Water brand updated successfully'},
        400: {'description': 'Validation error'},
        401: {'description': 'Authentication required'},
        403: {'description': 'Expert role required'},
        404: {'description': 'Water brand not found'}
    }
})
def update_water_brand(brand_name: str):
    """
    Update water brand (Expert only).
    """
    try:
        json_data = request.get_json()
        if not json_data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        store = get_water_brand_store()
        brand = store.get_brand_by_name(brand_name)
        if not brand:
            return jsonify({"error": f"Water brand '{brand_name}' not found"}), 404
        
        # Update fields
        for field in ['pH', 'turbidity', 'conductivity', 'tds', 'hardness', 'chloride', 'sulfate', 'nitrate', 'temperature', 'water_type', 'company', 'source_location', 'region']:
            if field in json_data:
                setattr(brand, field, json_data[field])
            # Handle special case for TDS vs tds (schema uses TDS, model uses tds)
            if field == 'tds' and 'TDS' in json_data:
                brand.tds = json_data['TDS']

        return jsonify({
            "message": "Water brand updated successfully",
            "brand": brand.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error updating water brand: {str(e)}")
        return jsonify({"error": f"Failed to update water brand: {str(e)}"}), 500
