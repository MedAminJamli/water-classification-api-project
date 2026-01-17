"""
Marshmallow schemas for water quality API input/output validation.
"""

from marshmallow import Schema, fields, validate, ValidationError
from typing import List


class WaterQualityInputSchema(Schema):
    """
    Input schema for water quality prediction request.
    All parameters are required and must be within valid ranges.
    """
    pH = fields.Float(
        required=True,
        validate=validate.Range(min=0, max=14),
        error_messages={"required": "pH is required", "invalid": "pH must be a number between 0 and 14"}
    )
    Turbidity = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        error_messages={"required": "Turbidity is required", "invalid": "Turbidity must be a non-negative number"}
    )
    Conductivity = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        error_messages={"required": "Conductivity is required", "invalid": "Conductivity must be a non-negative number"}
    )
    TDS = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        error_messages={"required": "TDS is required", "invalid": "TDS must be a non-negative number"}
    )
    Hardness = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        error_messages={"required": "Hardness is required", "invalid": "Hardness must be a non-negative number"}
    )
    Chloride = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        error_messages={"required": "Chloride is required", "invalid": "Chloride must be a non-negative number"}
    )
    Sulfate = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        error_messages={"required": "Sulfate is required", "invalid": "Sulfate must be a non-negative number"}
    )
    Nitrate = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        error_messages={"required": "Nitrate is required", "invalid": "Nitrate must be a non-negative number"}
    )
    Temperature = fields.Float(
        required=True,
        validate=validate.Range(min=-10, max=50),
        error_messages={"required": "Temperature is required", "invalid": "Temperature must be between -10 and 50°C"}
    )


class PredictionResponseSchema(Schema):
    """
    Response schema for water quality prediction.
    """
    prediction = fields.Str(
        required=True,
        validate=validate.OneOf(["Drinkable", "Non-Drinkable"]),
        error_messages={"required": "prediction is required"}
    )
    confidence = fields.Float(
        required=True,
        validate=validate.Range(min=0, max=1),
        error_messages={"required": "confidence is required"}
    )
    failed_parameters = fields.List(
        fields.Str(),
        required=True,
        error_messages={"required": "failed_parameters is required"}
    )


class HealthCheckResponseSchema(Schema):
    """
    Health check response schema.
    """
    status = fields.Str(required=True)
    message = fields.Str(required=True)


class WaterBrandInputSchema(Schema):
    """
    Input schema for adding a new water brand.
    """
    brand_name = fields.Str(required=True, error_messages={"required": "brand_name is required"})
    pH = fields.Float(required=True, validate=validate.Range(min=0, max=14))
    turbidity = fields.Float(required=True, validate=validate.Range(min=0))
    conductivity = fields.Float(required=True, validate=validate.Range(min=0))
    TDS = fields.Float(required=True, validate=validate.Range(min=0))
    hardness = fields.Float(required=True, validate=validate.Range(min=0))
    chloride = fields.Float(required=True, validate=validate.Range(min=0))
    sulfate = fields.Float(required=True, validate=validate.Range(min=0))
    nitrate = fields.Float(required=True, validate=validate.Range(min=0))
    temperature = fields.Float(required=True, validate=validate.Range(min=-10, max=50))
    water_type = fields.Str(required=False, allow_none=True)
    company = fields.Str(required=False, allow_none=True)
    source_location = fields.Str(required=False, allow_none=True)
    region = fields.Str(required=False, allow_none=True)


class LoginSchema(Schema):
    """
    Login request schema.
    """
    username = fields.Str(required=True)
    password = fields.Str(required=True)
