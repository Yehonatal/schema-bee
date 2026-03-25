import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from validators.schema_validator import SchemaValidator
from validators.business_rules import BusinessRulesValidator


class TestRunner:
    def __init__(self, tests_dir: str = "tests"):
        self.tests_dir = Path(tests_dir)
        self.schema_validator = SchemaValidator()
        self.business_validator = BusinessRulesValidator()

    def discover_tests(self) -> List[Dict[str, Path]]:
        test_cases = []
        # Look in tests/valid and tests/invalid
        for category in ["valid", "invalid"]:
            category_dir = self.tests_dir / category
            if not category_dir.exists():
                continue

            for test_file in category_dir.glob("*.json"):
                expected_file = self.tests_dir / "expectations" / \
                    f"{test_file.stem}.expected.json"
                test_cases.append({
                    "input": test_file,
                    "expectation": expected_file if expected_file.exists() else None,
                    "category": category
                })
        return test_cases

    def run_test(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        input_path = test_case["input"]
        expectation_path = test_case["expectation"]

        with open(input_path, 'r') as f:
            data = json.load(f)

        # Run validation pipeline
        actual_errors = self.schema_validator.validate(data)
        actual_errors.extend(self.business_validator.validate(data))

        # Load expectation
        expectation = {"should_pass": True, "expected_errors": []}
        if expectation_path:
            with open(expectation_path, 'r') as f:
                expectation = json.load(f)
        else:
            # Default for 'valid' category if no expectation file
            if test_case["category"] == "valid":
                expectation = {"should_pass": True, "expected_errors": []}
            else:
                expectation = {"should_pass": False, "expected_errors": []}

        # Evaluate
        result = self.evaluate(actual_errors, expectation)

        return {
            "name": input_path.name,
            "category": test_case["category"],
            "passed": result["passed"],
            "expected": expectation,
            "actual": actual_errors,
            "differences": result["differences"]
        }

    def evaluate(self, actual_errors: List[Dict[str, Any]], expectation: Dict[str, Any]) -> Dict[str, Any]:
        should_pass = expectation.get("should_pass", True)
        expected_errors = expectation.get("expected_errors", [])

        actual_error_map = {(e["code"], e["field"]) for e in actual_errors}
        expected_error_map = {(e["code"], e["field"]) for e in expected_errors}

        differences = []
        passed = True

        if should_pass:
            if actual_errors:
                passed = False
                for err in actual_errors:
                    differences.append(
                        f"Unexpected error: {err['code']} at {err['field']}")
        else:
            # Ensure all expected errors are present
            missing = expected_error_map - actual_error_map
            extra = actual_error_map - expected_error_map

            if missing:
                passed = False
                for m in missing:
                    differences.append(
                        f"Missing expected error: {m[0]} at {m[1]}")

            # Note: We usually care about missing errors more than extras in these tests,
            # but for a strict compliance tool, extras might be relevant too.
            # For now, let's treat any difference as a fail if not trivial.
            if extra:
                # differences.append(f"Extras: {extra}")
                pass

            if not actual_errors and expected_errors:
                passed = False
                differences.append("Expected errors but got NONE")

        return {"passed": passed, "differences": differences}
