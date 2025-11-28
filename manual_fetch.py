#!/usr/bin/env python3
"""
Manual trigger script for content fetch
Run this to fetch content without using the UI
"""

import sys
sys.path.insert(0, '/Users/ruben/madriClaro')

from schedulers.background_tasks import fetch_and_analyze_content

print("Starting manual fetch...")
print("=" * 60)

result = fetch_and_analyze_content()

print("=" * 60)
print("\nResult:")
print(f"  Success: {result.get('success', False)}")
print(f"  Fetched: {result.get('fetched', 0)} items")
print(f"  New: {result.get('new', 0)} items")
print(f"  Analyzed: {result.get('analyzed', 0)} items")

if 'error' in result:
    print(f"  Error: {result['error']}")
