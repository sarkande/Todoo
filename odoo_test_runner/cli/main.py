"""CLI entry points for Odoo Test Runner."""
import argparse
import sys

from .formatters import format_results, format_coverage


def run_server(host: str, port: int, use_ngrok: bool = False, use_v2: bool = False):
    """Start the FastAPI web server."""
    import uvicorn

    if use_v2:
        from ..api import app_v2 as app
    else:
        from ..api import app

    ngrok_url = None
    if use_ngrok:
        from pyngrok import ngrok
        ngrok_url = ngrok.connect(port).public_url

    print(f"\n{'='*50}")
    print("  Odoo Test Runner" + (" v2 (Beta)" if use_v2 else ""))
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


def run_cli(
    container: str,
    test_tags: str,
    db_name: str,
    db_host: str,
    db_password: str,
    odoo_port: int,
    export_format: str | None,
    verbose: bool = False,
    with_coverage: bool = False,
    coverage_html_dir: str | None = None,
    strict: bool = False
):
    """Run tests in CLI mode."""
    from datetime import datetime
    import uuid

    from ..services.docker import get_container_by_id, run_tests_sync, list_containers
    from ..services.coverage import ensure_coverage_installed, get_coverage_report, generate_coverage_html, copy_coverage_html
    from ..services.log_parser import parse_logs, extract_summary
    from ..core.models import TestParams, TestRun, TestStatus
    from ..exporters import export_json, export_csv, export_html, export_pdf

    # Validate container
    container_obj = get_container_by_id(container)
    if not container_obj:
        print(f"\033[91m✗ Container '{container}' not found\033[0m")
        print(f"\n\033[90mAvailable containers:\033[0m")
        for c in list_containers():
            print(f"  • {c.name} \033[90m({c.image})\033[0m")
        sys.exit(1)

    # Check coverage availability
    if with_coverage:
        try:
            ensure_coverage_installed(container_obj.name)
        except Exception:
            print(f"\033[91m✗ Failed to install coverage in container\033[0m")
            sys.exit(1)

    # Header
    print(f"\n\033[1m🧪 Odoo Test Runner\033[0m")
    print(f"\033[90m{'─'*40}\033[0m")
    print(f"  Container: \033[92m{container_obj.name}\033[0m")
    print(f"  Tests:     {test_tags}")
    if with_coverage:
        print(f"  Coverage:  \033[96menabled\033[0m")
    if strict:
        print(f"  Mode:      \033[93mstrict\033[0m (error/warning logs = failure)")
    print(f"\033[90m{'─'*40}\033[0m\n")

    # Build params
    params = TestParams(
        test_tags=test_tags,
        db_name=db_name,
        db_host=db_host,
        db_password=db_password,
        http_port=odoo_port
    )

    # Run tests
    print(f"\033[90mRunning tests...\033[0m", end='', flush=True)
    lines = run_tests_sync(container_obj.name, params, with_coverage=with_coverage)
    test_count = len([l for l in lines if 'Starting ' in l and '...' in l])
    print(f" \033[92mdone\033[0m ({test_count} tests)")

    # Parse results
    results = parse_logs(lines)
    summary = extract_summary(results)

    # Verbose mode
    if verbose:
        print(f"\033[90m{'─'*40}\033[0m")
        print(f"\033[1mRaw Logs:\033[0m\n")
        for line in lines:
            if 'ERROR' in line or 'FAIL' in line:
                print(f"\033[91m{line}\033[0m")
            elif 'Starting' in line:
                print(f"\033[92m{line}\033[0m")
            else:
                print(f"\033[90m{line}\033[0m")
        print(f"\033[90m{'─'*40}\033[0m\n")

    # Format and print results
    format_results(results, summary)

    # Coverage report
    if with_coverage:
        cov = get_coverage_report(container_obj.name)
        format_coverage(cov)

        if coverage_html_dir:
            print(f"\033[90mGenerating HTML coverage report...\033[0m", end='', flush=True)
            generate_coverage_html(container_obj.name)
            copy_coverage_html(container_obj.name, coverage_html_dir)
            print(f" \033[92mdone\033[0m")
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
            with open(filename, 'w') as f:
                f.write(export_json(run))
        elif export_format == 'csv':
            with open(filename, 'w') as f:
                f.write(export_csv(run))
        elif export_format == 'html':
            with open(filename, 'w') as f:
                f.write(export_html(run))
        elif export_format == 'pdf':
            with open(filename, 'wb') as f:
                f.write(export_pdf(run))

        print(f"Results exported to: {filename}")

    # Check for tests with error/warning logs (unstable)
    tests_with_errors = sum(1 for r in results if r.status == TestStatus.PASSED and r.error_log_count > 0)
    tests_with_warnings = sum(1 for r in results if r.status == TestStatus.PASSED and r.warning_log_count > 0)

    # Exit code
    # In strict mode, tests with error or warning logs are considered failures
    if summary['failed'] > 0 or summary['errors'] > 0:
        sys.exit(1)
    elif strict and (tests_with_errors > 0 or tests_with_warnings > 0):
        issues = []
        if tests_with_errors > 0:
            issues.append(f"{tests_with_errors} with ERROR logs")
        if tests_with_warnings > 0:
            issues.append(f"{tests_with_warnings} with WARNING logs")
        print(f"\033[93m⚠ Strict mode: test(s) passed but had issues: {', '.join(issues)}\033[0m")
        sys.exit(1)
    else:
        sys.exit(0)


def create_parser(v2: bool = False) -> argparse.ArgumentParser:
    """Create the argument parser."""
    description = 'Odoo Test Runner v2 (Beta) - Next.js Frontend' if v2 else 'Odoo Test Runner - Run and monitor Odoo tests via Docker'

    parser = argparse.ArgumentParser(
        description=description,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  todoo                                        # Start web server on localhost:8080
  todoo -N                                     # Start with ngrok tunnel (public URL)
  todoo --cli -c odoo -t /MyModule             # Run tests in CLI mode
  todoo --cli -c odoo -t /MyModule -C          # Run with coverage report
  todoo --cli -c odoo -t /MyModule -p 8071     # Use custom Odoo port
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
    # Improved: --odoo-port with -p alias (renamed from --http-port)
    parser.add_argument('-p', '--odoo-port', type=int, default=8070,
                        help='Odoo HTTP port (default: 8070)')
    # Keep --http-port as hidden alias for backwards compatibility
    parser.add_argument('--http-port', type=int, dest='odoo_port',
                        help=argparse.SUPPRESS)
    parser.add_argument('--export', '-e', choices=['json', 'csv', 'html', 'pdf'],
                        help='Export format for results')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Show full Odoo logs (verbose mode)')
    parser.add_argument('-S', '--strict', action='store_true',
                        help='Strict mode: fail if any test has ERROR or WARNING logs (even if test passes)')
    parser.add_argument('-C', '--coverage', action='store_true',
                        help='Run tests with coverage report')
    parser.add_argument('--coverage-html', metavar='DIR',
                        help='Export HTML coverage report to directory')

    return parser


def main():
    """Entry point for todoo."""
    parser = create_parser(v2=False)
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
            odoo_port=args.odoo_port,
            export_format=args.export,
            verbose=args.verbose,
            with_coverage=args.coverage or args.coverage_html,
            coverage_html_dir=args.coverage_html,
            strict=args.strict
        )
    else:
        host = '0.0.0.0' if (args.public or args.ngrok) else args.host
        run_server(host, args.port, use_ngrok=args.ngrok)


def main_beta():
    """Entry point for todoo-beta (v2 frontend)."""
    parser = create_parser(v2=True)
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
            odoo_port=args.odoo_port,
            export_format=args.export,
            verbose=args.verbose,
            with_coverage=args.coverage or args.coverage_html,
            coverage_html_dir=args.coverage_html,
            strict=args.strict
        )
    else:
        host = '0.0.0.0' if (args.public or args.ngrok) else args.host
        run_server(host, args.port, use_ngrok=args.ngrok, use_v2=True)
