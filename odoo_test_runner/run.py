#!/usr/bin/env python3
"""
Odoo Test Runner - Entry Point

Usage:
    todoo                                       # Start web server
    todoo -N                                    # Start with ngrok tunnel
    todoo --cli -c X -t /Module                 # CLI mode
"""

import argparse
import sys
import asyncio


def run_server(host: str, port: int, use_ngrok: bool = False, use_v2: bool = False):
    """Start the FastAPI web server."""
    import uvicorn

    if use_v2:
        from .app_v2 import app_v2 as app
    else:
        from .app import app

    ngrok_url = None
    if use_ngrok:
        from pyngrok import ngrok
        ngrok_url = ngrok.connect(port).public_url

    print(f"\n{'='*50}")
    print("  Odoo Test Runner")
    print(f"{'='*50}")
    print(f"  Local:  http://{host}:{port}")
    if ngrok_url:
        print(f"  Public: {ngrok_url}")
    print(f"  Press Ctrl+C to stop")
    print(f"{'='*50}\n")

    try:
        uvicorn.run(app, host=host, port=port)
    finally:
        if use_ngrok:
            ngrok.disconnect(ngrok_url)


def run_cli(container: str, test_tags: str, db_name: str, db_host: str,
            db_password: str, http_port: int, export_format: str | None,
            verbose: bool = False, with_coverage: bool = False,
            coverage_html_dir: str | None = None):
    """Run tests in CLI mode."""
    from .docker_service import (
        get_container_by_id, run_tests_sync, list_containers,
        ensure_coverage_installed, get_coverage_report,
        generate_coverage_html, copy_coverage_html
    )
    from .log_parser import parse_logs, extract_summary
    from .models import TestParams, TestRun, TestStatus
    from . import exporters
    from datetime import datetime
    import uuid

    # Colors
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    GRAY = '\033[90m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

    # Validate container
    container_obj = get_container_by_id(container)
    if not container_obj:
        print(f"{RED}✗ Container '{container}' not found{RESET}")
        print(f"\n{GRAY}Available containers:{RESET}")
        for c in list_containers():
            print(f"  • {c.name} {GRAY}({c.image}){RESET}")
        sys.exit(1)

    # Check coverage availability
    if with_coverage:
        if not ensure_coverage_installed(container_obj.name):
            print(f"{RED}✗ Failed to install coverage in container{RESET}")
            sys.exit(1)

    # Header
    print(f"\n{BOLD}🧪 Odoo Test Runner{RESET}")
    print(f"{GRAY}{'─'*40}{RESET}")
    print(f"  Container: {GREEN}{container_obj.name}{RESET}")
    print(f"  Tests:     {test_tags}")
    if with_coverage:
        print(f"  Coverage:  {CYAN}enabled{RESET}")
    print(f"{GRAY}{'─'*40}{RESET}\n")

    # Build params
    params = TestParams(
        test_tags=test_tags,
        db_name=db_name,
        db_host=db_host,
        db_password=db_password,
        http_port=http_port
    )

    # Run tests
    print(f"{GRAY}Running tests...{RESET}", end='', flush=True)
    lines = run_tests_sync(container_obj.name, params, with_coverage=with_coverage)
    test_count = len([l for l in lines if 'Starting ' in l and '...' in l])
    print(f" {GREEN}done{RESET} ({test_count} tests)")

    # Parse results
    results = parse_logs(lines)
    summary = extract_summary(results)

    # Verbose mode: print all logs
    if verbose:
        print(f"{GRAY}{'─'*40}{RESET}")
        print(f"{BOLD}Raw Logs:{RESET}\n")
        for line in lines:
            if 'ERROR' in line or 'FAIL' in line:
                print(f"{RED}{line}{RESET}")
            elif 'Starting' in line:
                print(f"{GREEN}{line}{RESET}")
            else:
                print(f"{GRAY}{line}{RESET}")
        print(f"{GRAY}{'─'*40}{RESET}\n")

    # Print results by status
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

    # Coverage report
    if with_coverage:
        print(f"{BOLD}📊 Coverage Report{RESET}")
        print(f"{GRAY}{'─'*40}{RESET}")
        cov = get_coverage_report(container_obj.name)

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

        # Generate HTML report if requested
        if coverage_html_dir:
            print(f"{GRAY}Generating HTML coverage report...{RESET}", end='', flush=True)
            generate_coverage_html(container_obj.name)
            copy_coverage_html(container_obj.name, coverage_html_dir)
            print(f" {GREEN}done{RESET}")
            print(f"  Report saved to: {coverage_html_dir}/")
            print()

    # Export if requested
    if export_format:
        run = TestRun(
            id=str(uuid.uuid4())[:8],
            container=container_obj.name,
            test_tags=test_tags,
            started_at=datetime.now(),
            finished_at=datetime.now(),
            status=TestStatus.FAILED if summary['failed'] > 0 or summary['errors'] > 0 else TestStatus.PASSED,
            results=results,
            raw_logs=lines
        )

        filename = f"test_results.{export_format}"
        if export_format == 'json':
            content = exporters.export_json(run)
            with open(filename, 'w') as f:
                f.write(content)
        elif export_format == 'csv':
            content = exporters.export_csv(run)
            with open(filename, 'w') as f:
                f.write(content)
        elif export_format == 'html':
            content = exporters.export_html(run)
            with open(filename, 'w') as f:
                f.write(content)
        elif export_format == 'pdf':
            content = exporters.export_pdf(run)
            with open(filename, 'wb') as f:
                f.write(content)

        print(f"Results exported to: {filename}")

    # Exit code based on results
    sys.exit(0 if summary['failed'] == 0 and summary['errors'] == 0 else 1)


def main():
    parser = argparse.ArgumentParser(
        description='Odoo Test Runner - Run and monitor Odoo tests via Docker',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  todoo                                        # Start web server on localhost:8080
  todoo -N                                     # Start with ngrok tunnel (public URL)
  todoo --cli -c odoo -t /MyModule             # Run tests in CLI mode
  todoo --cli -c odoo -t /MyModule -C          # Run with coverage report
  todoo --cli -c odoo -t /MyModule --coverage-html ./cov  # Export HTML coverage
        """
    )

    # Server mode options
    parser.add_argument('--host', default='127.0.0.1',
                        help='Server host (default: 127.0.0.1)')
    parser.add_argument('-P', '--public', action='store_true',
                        help='Listen on all interfaces (0.0.0.0)')
    parser.add_argument('-N', '--ngrok', action='store_true',
                        help='Expose via ngrok tunnel (includes -P)')
    parser.add_argument('--port', type=int, default=8080,
                        help='Server port (default: 8080)')

    # CLI mode options
    parser.add_argument('--cli', action='store_true',
                        help='Run in CLI mode (no web server)')
    parser.add_argument('-c', '--container',
                        help='Docker container name or ID')
    parser.add_argument('-t', '--test-tags',
                        help='Test tags (e.g., /ModuleName)')
    parser.add_argument('--db-name', default='odoo',
                        help='Database name (default: odoo)')
    parser.add_argument('--db-host', default='db',
                        help='Database host (default: db)')
    parser.add_argument('--db-password', default='odoo',
                        help='Database password (default: odoo)')
    parser.add_argument('--http-port', type=int, default=8070,
                        help='Odoo HTTP port (default: 8070)')
    parser.add_argument('--export', choices=['json', 'csv', 'html', 'pdf'],
                        help='Export format for results')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Show full Odoo logs (verbose mode)')
    parser.add_argument('-C', '--coverage', action='store_true',
                        help='Run tests with coverage report')
    parser.add_argument('--coverage-html', metavar='DIR',
                        help='Export HTML coverage report to directory')

    args = parser.parse_args()

    if args.cli:
        if not args.container:
            parser.error('--container is required in CLI mode')
        if not args.test_tags:
            parser.error('--test-tags is required in CLI mode')
        run_cli(
            container=args.container,
            test_tags=args.test_tags,
            db_name=args.db_name,
            db_host=args.db_host,
            db_password=args.db_password,
            http_port=args.http_port,
            export_format=args.export,
            verbose=args.verbose,
            with_coverage=args.coverage or args.coverage_html,
            coverage_html_dir=args.coverage_html
        )
    else:
        host = '0.0.0.0' if (args.public or args.ngrok) else args.host
        run_server(host, args.port, use_ngrok=args.ngrok)


def main_beta():
    """Entry point for todoo-beta (v2 frontend)."""
    parser = argparse.ArgumentParser(
        description='Odoo Test Runner v2 (Beta) - Next.js Frontend',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  todoo-beta                                   # Start web server with v2 UI
  todoo-beta -N                                # Start with ngrok tunnel
  todoo-beta --cli -c odoo -t /MyModule        # Run tests in CLI mode
        """
    )

    # Server mode options
    parser.add_argument('--host', default='127.0.0.1',
                        help='Server host (default: 127.0.0.1)')
    parser.add_argument('-P', '--public', action='store_true',
                        help='Listen on all interfaces (0.0.0.0)')
    parser.add_argument('-N', '--ngrok', action='store_true',
                        help='Expose via ngrok tunnel (includes -P)')
    parser.add_argument('--port', type=int, default=8080,
                        help='Server port (default: 8080)')

    # CLI mode options (same as main)
    parser.add_argument('--cli', action='store_true',
                        help='Run in CLI mode (no web server)')
    parser.add_argument('-c', '--container',
                        help='Docker container name or ID')
    parser.add_argument('-t', '--test-tags',
                        help='Test tags (e.g., /ModuleName)')
    parser.add_argument('--db-name', default='odoo',
                        help='Database name (default: odoo)')
    parser.add_argument('--db-host', default='db',
                        help='Database host (default: db)')
    parser.add_argument('--db-password', default='odoo',
                        help='Database password (default: odoo)')
    parser.add_argument('--http-port', type=int, default=8070,
                        help='Odoo HTTP port (default: 8070)')
    parser.add_argument('--export', choices=['json', 'csv', 'html', 'pdf'],
                        help='Export format for results')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Show full Odoo logs (verbose mode)')
    parser.add_argument('-C', '--coverage', action='store_true',
                        help='Run tests with coverage report')
    parser.add_argument('--coverage-html', metavar='DIR',
                        help='Export HTML coverage report to directory')

    args = parser.parse_args()

    if args.cli:
        if not args.container:
            parser.error('--container is required in CLI mode')
        if not args.test_tags:
            parser.error('--test-tags is required in CLI mode')
        run_cli(
            container=args.container,
            test_tags=args.test_tags,
            db_name=args.db_name,
            db_host=args.db_host,
            db_password=args.db_password,
            http_port=args.http_port,
            export_format=args.export,
            verbose=args.verbose,
            with_coverage=args.coverage or args.coverage_html,
            coverage_html_dir=args.coverage_html
        )
    else:
        host = '0.0.0.0' if (args.public or args.ngrok) else args.host
        run_server(host, args.port, use_ngrok=args.ngrok, use_v2=True)


if __name__ == '__main__':
    main()
