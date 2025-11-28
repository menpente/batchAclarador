#!/usr/bin/env python3
"""
Quick test script to verify all imports work correctly
"""

import sys

def test_imports():
    """Test all critical imports"""
    print("Testing imports...")
    
    try:
        print("✓ Standard library imports...")
        import gradio as gr
        import pandas as pd
        import plotly.express as px
        import plotly.graph_objects as go
        from datetime import datetime, timedelta
        import logging
        import os
        
        print("✓ Config modules...")
        from config.database import init_storage, CONTENT_ITEMS_PATH, CLARITY_ANALYSES_PATH
        from config.google_auth import get_authorization_url, is_authenticated
        
        print("✓ Storage modules...")
        from storage.repository import ContentRepository
        
        print("✓ Scheduler modules...")
        from schedulers.background_tasks import analyze_folder
        
        print("✓ Fetcher modules...")
        from fetchers.google_drive_fetcher import GoogleDriveFetcher, SUPPORTED_MIME_TYPES
        
        print("✓ Utility modules...")
        from utils.logger import setup_logging
        from utils.credentials_manager import has_valid_credentials
        
        print("✓ Processor modules...")
        from processors.document_processor import DocumentProcessor
        
        print("\n✅ All imports successful!")
        return True
        
    except ImportError as e:
        print(f"\n❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_storage_init():
    """Test storage initialization"""
    print("\nTesting storage initialization...")
    try:
        from config.database import init_storage
        init_storage()
        print("✅ Storage initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Storage initialization error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_repository():
    """Test repository functionality"""
    print("\nTesting repository...")
    try:
        from storage.repository import ContentRepository
        repo = ContentRepository()
        stats = repo.get_statistics()
        print(f"✅ Repository working. Stats: {stats}")
        return True
    except Exception as e:
        print(f"❌ Repository error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Batch Aclarador - Import Test")
    print("=" * 60)
    
    success = True
    
    success &= test_imports()
    success &= test_storage_init()
    success &= test_repository()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ All tests passed!")
        sys.exit(0)
    else:
        print("❌ Some tests failed")
        sys.exit(1)

