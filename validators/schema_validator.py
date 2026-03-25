import json
from pathlib import Path
from jsonschema import Draft7Validator, ValidationError
from typing import List, Dict, Any


class SchemaValidator:
    def __init__(self, schema_path: str = "schema/invoice_schema.json"):
        self.schema_path = Path(schema_path)
        with open(self.schema_path, 'r') as f:
            self.schema = json.load(f)
        self.validator = Draft7Validator(self.schema)

    def validate(self, data: Dict[Any, Any]) -> List[Dict[str, Any]]:
        errors = []
        for error in self.validator.iter_errors(data):
            # Extract path to the field (e.g., "BuyerDetails.TIN")
            path = ".".join([str(p) for p in error.path]
                            ) if error.path else "root"

            errors.append({
                "code": "SCHEMA-001",
                "type": "SCHEMA_ERROR",
                "field": path,
                "message": error.message,
                "severity": "ERROR",
                "raw_error": str(error) if hasattr(error, 'message') else str(error)
            })
        return errors
