from typing import List, Dict, Any
from colorama import Fore, Style, init

init(autoreset=True)


class ReportFormatter:
    @staticmethod
    def print_summary(results: List[Dict[str, Any]]):
        total = len(results)
        passed = sum(1 for r in results if r["passed"])
        failed = total - passed

        print("\n" + "-"*40)
        print("Test Report Summary")
        print("-"*40)

        for res in results:
            status = f"{Fore.GREEN}✔ PASS" if res["passed"] else f"{Fore.RED}✖ FAIL"
            print(f"{status} {res['name']}")
            if not res["passed"]:
                for diff in res["differences"]:
                    print(f"  {Fore.YELLOW}└─ {diff}")

        print("\n" + "-"*40)
        color = Fore.GREEN if failed == 0 else Fore.RED
        print(f"Summary:")
        print(f"Total:  {total}")
        print(f"Passed: {passed}")
        print(f"{color}Failed: {failed}")
        print("-"*40)

    @staticmethod
    def print_verbose(results: List[Dict[str, Any]]):
        for res in results:
            print(f"\nTest: {Fore.CYAN}{res['name']}")
            print(f"Category: {res['category']}")

            print("Expected Errors:")
            expected = res["expected"].get("expected_errors", [])
            if not expected:
                print("- NONE")
            for e in expected:
                print(f"- {e['code']} → {e['field']}")

            print("Actual Errors:")
            if not res["actual"]:
                print("- NONE")
            for a in res["actual"]:
                print(f"- {a['code']} → {a['field']}")

            status = f"{Fore.GREEN}PASS" if res["passed"] else f"{Fore.RED}FAIL"
            print(f"Result: {status}")
            if not res["passed"]:
                print(f"Differences: {', '.join(res['differences'])}")
            print("-" * 20)
