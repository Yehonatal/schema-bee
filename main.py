import argparse
import json
import sys
from pathlib import Path
from validators.schema_validator import SchemaValidator
from validators.business_rules import BusinessRulesValidator
from formatters.error_formatter import ErrorFormatter
from engine.test_runner import TestRunner
from formatters.report_formatter import ReportFormatter


def main():
    parser = argparse.ArgumentParser(
        description="Terminal-Based EIMS Invoice Validator & Test Engine")
    parser.add_argument("action", choices=[
                        "validate", "test"], help="Action to perform")
    parser.add_argument(
        "path", help="Path to the invoice JSON file or tests directory")
    parser.add_argument("--pretty", action="store_true",
                        help="Formatted JSON output (for validate)")
    parser.add_argument("--debug", action="store_true",
                        help="Include raw validation details (for validate)")
    parser.add_argument("--verbose", action="store_true",
                        help="Detailed test reporting (for test)")

    args = parser.parse_args()

    if args.action == "validate":
        validate_invoice(args.path, args.pretty, args.debug)
    elif args.action == "test":
        run_tests(args.path, args.verbose)


def validate_invoice(file_path: str, pretty: bool, debug: bool):
    path = Path(file_path)
    if not path.is_file():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    try:
        with open(path, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format: {e}")
        sys.exit(1)

    # 1. Schema Validation
    schema_validator = SchemaValidator()
    errors = schema_validator.validate(data)

    # 2. Business Rule Validation
    business_validator = BusinessRulesValidator()
    business_errors = business_validator.validate(data)
    errors.extend(business_errors)

    # 3. Output
    formatter = ErrorFormatter()
    if pretty:
        formatter.format_pretty(errors)
    elif debug:
        formatter.format_debug(errors, data)
    else:
        formatter.format_default(errors)


def run_tests(tests_dir: str, verbose: bool):
    runner = TestRunner(tests_dir)
    test_cases = runner.discover_tests()

    if not test_cases:
        print(f"No test cases found in {tests_dir}")
        return

    print(f"Running {len(test_cases)} tests...\n")
    results = [runner.run_test(tc) for tc in test_cases]

    formatter = ReportFormatter()
    if verbose:
        formatter.print_verbose(results)

    formatter.print_summary(results)


if __name__ == "__main__":
    main()
