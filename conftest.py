"""
conftest.py — pytest configuration for Enterprise HR AI test suite.
"""
import sys
import os

# Add project root to sys.path so `app.*` imports work in tests
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
