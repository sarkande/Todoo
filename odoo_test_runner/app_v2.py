"""Backwards compatibility - v2 app is now part of api module."""
from .api.app import app_v2

__all__ = ['app_v2']
