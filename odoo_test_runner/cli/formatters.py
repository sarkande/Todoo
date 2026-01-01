"""Output formatters for CLI mode."""
from ..core.models import TestResult, TestStatus
from ..services.coverage import CoverageResult

# ANSI color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
GRAY = '\033[90m'
CYAN = '\033[96m'
BOLD = '\033[1m'
RESET = '\033[0m'


def format_results(results: list[TestResult], summary: dict):
    """Format and print test results."""
    passed = [r for r in results if r.status == TestStatus.PASSED]
    failed = [r for r in results if r.status == TestStatus.FAILED]
    errors = [r for r in results if r.status == TestStatus.ERROR]

    # Show passed tests (compact)
    if passed:
        print(f"{GREEN}✓ Passed ({len(passed)}){RESET}")
        for r in passed:
            ts = f" {GRAY}{r.timestamp}{RESET}" if r.timestamp else ""
            print(f"  {GREEN}✓{RESET} {r.test_class}.{r.test_method}{ts}")
        print()

    # Show failed tests (with error details)
    if failed:
        print(f"{RED}✗ Failed ({len(failed)}){RESET}")
        for r in failed:
            ts = f" {GRAY}{r.timestamp}{RESET}" if r.timestamp else ""
            print(f"  {RED}✗{RESET} {r.test_class}.{r.test_method}{ts}")
            if r.error_message:
                print(f"    {RED}└─ {r.error_message}{RESET}")
        print()

    # Show errors (with error details)
    if errors:
        print(f"{YELLOW}⚠ Errors ({len(errors)}){RESET}")
        for r in errors:
            ts = f" {GRAY}{r.timestamp}{RESET}" if r.timestamp else ""
            print(f"  {YELLOW}⚠{RESET} {r.test_class}.{r.test_method}{ts}")
            if r.error_message:
                print(f"    {YELLOW}└─ {r.error_message}{RESET}")
        print()

    # Summary box
    total = summary['total']
    p = summary['passed']
    f = summary['failed']
    e = summary['errors']

    status_icon = f"{GREEN}✓{RESET}" if (f == 0 and e == 0) else f"{RED}✗{RESET}"

    print(f"{GRAY}{'─'*40}{RESET}")
    print(f"{BOLD}Summary:{RESET} {status_icon}")
    print(f"  {total} total | {GREEN}{p} passed{RESET} | {RED}{f} failed{RESET} | {YELLOW}{e} errors{RESET}")
    print(f"{GRAY}{'─'*40}{RESET}\n")


def format_coverage(cov: CoverageResult):
    """Format and print coverage report."""
    print(f"{BOLD}📊 Coverage Report{RESET}")
    print(f"{GRAY}{'─'*40}{RESET}")

    if cov.files:
        # Header
        print(f"  {'File':<30} {'Stmts':>6} {'Miss':>6} {'Cover':>7}")
        print(f"  {'-'*30} {'-'*6} {'-'*6} {'-'*7}")

        # Files sorted by coverage (lowest first)
        for file in sorted(cov.files, key=lambda x: x['coverage']):
            name = file['name'][:30]
            cov_pct = file['coverage']
            # Color based on coverage
            if cov_pct >= 80:
                color = GREEN
            elif cov_pct >= 60:
                color = YELLOW
            else:
                color = RED
            print(f"  {name:<30} {file['statements']:>6} {file['missing']:>6} {color}{cov_pct:>6}%{RESET}")

        # Total
        print(f"  {'-'*30} {'-'*6} {'-'*6} {'-'*7}")
        total_color = GREEN if cov.total_coverage >= 80 else (YELLOW if cov.total_coverage >= 60 else RED)
        print(f"  {'TOTAL':<30} {cov.total_statements:>6} {cov.total_missing:>6} {total_color}{cov.total_coverage:>6}%{RESET}")
    else:
        print(f"  {GRAY}No coverage data available{RESET}")

    print(f"{GRAY}{'─'*40}{RESET}\n")
