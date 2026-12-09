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
    # Separate passed tests into clean and those with error/warning logs
    passed_clean = [r for r in results if r.status == TestStatus.PASSED and r.error_log_count == 0 and r.warning_log_count == 0]
    passed_with_issues = [r for r in results if r.status == TestStatus.PASSED and (r.error_log_count > 0 or r.warning_log_count > 0)]
    failed = [r for r in results if r.status == TestStatus.FAILED]
    errors = [r for r in results if r.status == TestStatus.ERROR]
    skipped = [r for r in results if r.status == TestStatus.SKIPPED]

    # Show passed tests with error/warning logs (unstable) - FIRST for visibility
    if passed_with_issues:
        print(f"{YELLOW}⚠ Passed with issues ({len(passed_with_issues)}){RESET}")
        for r in passed_with_issues:
            ts = f" {GRAY}{r.timestamp}{RESET}" if r.timestamp else ""
            print(f"  {YELLOW}⚠{RESET} {r.test_class}.{r.test_method}{ts}")
            issues = []
            if r.error_log_count > 0:
                issues.append(f"{r.error_log_count} ERROR")
            if r.warning_log_count > 0:
                issues.append(f"{r.warning_log_count} WARNING")
            print(f"    {YELLOW}└─ {' + '.join(issues)} log(s) detected{RESET}")
        print()

    # Show clean passed tests (compact)
    if passed_clean:
        print(f"{GREEN}✓ Passed ({len(passed_clean)}){RESET}")
        for r in passed_clean:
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
            if r.failure_line:
                print(f"    {GRAY}└─ {r.failure_file}:{r.failure_line}{RESET}")
            for sub in r.sub_results:
                if sub.status == TestStatus.FAILED:
                    print(f"    {RED}└─ {sub.name}{RESET}")
        print()

    # Show skipped tests: not run, so neither passed nor failed
    if skipped:
        print(f"{GRAY}○ Skipped ({len(skipped)}){RESET}")
        for r in skipped:
            reason = f" {GRAY}({r.skip_reason}){RESET}" if r.skip_reason else ""
            print(f"  {GRAY}○{RESET} {r.test_class}.{r.test_method}{reason}")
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
    unstable = len(passed_with_issues)

    # Status: red if failures, yellow if unstable (passed with issues), green otherwise
    if f > 0 or e > 0:
        status_icon = f"{RED}✗{RESET}"
    elif unstable > 0:
        status_icon = f"{YELLOW}⚠{RESET}"
    else:
        status_icon = f"{GREEN}✓{RESET}"

    print(f"{GRAY}{'─'*40}{RESET}")
    print(f"{BOLD}Summary:{RESET} {status_icon}")
    summary_line = f"  {total} total | {GREEN}{p} passed{RESET}"
    if unstable > 0:
        summary_line += f" ({YELLOW}{unstable} with issues{RESET})"
    summary_line += f" | {RED}{f} failed{RESET} | {YELLOW}{e} errors{RESET}"
    if summary.get('skipped'):
        summary_line += f" | {GRAY}{summary['skipped']} skipped{RESET}"
    print(summary_line)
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
