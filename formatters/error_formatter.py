import json
from typing import List, Dict, Any
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)


class ErrorFormatter:
    @staticmethod
    def format_default(errors: List[Dict[str, Any]]):
        if not errors:
            print(f"{Fore.GREEN}✔ Invoice is valid")
            return

        print(f"{Fore.RED}❌ Validation Failed ({len(errors)} errors)\n")
        for error in errors:
            code = error.get("code", "UNKNOWN")
            field = error.get("field", "root")
            message = error.get("message", "No message provided")

            print(f"{Fore.YELLOW}[{code}] {Fore.CYAN}{field}")
            print(f"{message}\n")

    @staticmethod
    def format_pretty(errors: List[Dict[str, Any]]):
        if not errors:
            output = {"status": "success", "message": "Invoice is valid"}
        else:
            output = {
                "status": "error",
                "error_count": len(errors),
                "errors": errors
            }
        print(json.dumps(output, indent=2))

    @staticmethod
    def format_debug(errors: List[Dict[str, Any]], data: Dict[Any, Any]):
        # Full output includes raw error details and payload snippet
        output = {
            "status": "error",
            "error_count": len(errors),
            "errors": errors,
            "payload_snippet": str(data)[:500] + "..." if len(str(data)) > 500 else data
        }
        print(json.dumps(output, indent=2))
