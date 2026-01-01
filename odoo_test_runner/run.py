"""Backwards compatibility - CLI is now in cli module."""
from .cli.main import main, main_beta, run_server, run_cli, create_parser

__all__ = ['main', 'main_beta', 'run_server', 'run_cli', 'create_parser']

if __name__ == '__main__':
    main()
