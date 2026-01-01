"""Backwards compatibility - imports from services.log_parser."""
from .services.log_parser import (
    TestInfo, LogParser, parse_logs, extract_summary
)

__all__ = ['TestInfo', 'LogParser', 'parse_logs', 'extract_summary']
