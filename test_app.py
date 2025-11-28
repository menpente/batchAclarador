#!/usr/bin/env python3
"""
Test the app with mocked dependencies to verify UI can load
"""

import sys
import os

def test_app_imports():
    """Test if app can be imported (with mocked missing dependencies)"""
    print("Testing app imports...")
    
    # Mock gradio if not available
    try:
        import gradio
    except ImportError:
        print("  ⚠️  Gradio not installed - creating mock")
        import types
        gradio_mock = types.ModuleType('gradio')
        gradio_mock.Blocks = lambda *args, **kwargs: type('Mock', (), {'load': lambda self, fn, outputs: None})()
        gradio_mock.Tab = lambda *args: type('Mock', (), {})()
        gradio_mock.Markdown = lambda *args: None
        gradio_mock.Button = lambda *args, **kwargs: type('Mock', (), {'click': lambda *args: None})()
        gradio_mock.JSON = lambda *args, **kwargs: None
        gradio_mock.Textbox = lambda *args, **kwargs: None
        gradio_mock.Slider = lambda *args, **kwargs: None
        gradio_mock.Dropdown = lambda *args, **kwargs: None
        gradio_mock.Radio = lambda *args, **kwargs: None
        gradio_mock.Dataframe = lambda *args, **kwargs: None
        gradio_mock.Plot = lambda *args, **kwargs: None
        gradio_mock.Row = lambda *args: type('Mock', (), {'__enter__': lambda: None, '__exit__': lambda *args: None})()
        gradio_mock.State = lambda *args, **kwargs: None
        gradio_mock.Checkboxgroup = lambda *args, **kwargs: None
        gradio_mock.themes = type('Mock', (), {'Soft': lambda: None})()
        sys.modules['gradio'] = gradio_mock
    
    try:
        print("  ✓ Attempting to import app modules...")
        
        # Test core modules
        from config.database import init_storage
        print("  ✓ Database module")
        
        from storage.repository import ContentRepository
        repo = ContentRepository()
        print("  ✓ Repository module")
        
        from config.google_auth import is_authenticated
        print("  ✓ Google auth module")
        
        from utils.credentials_manager import has_valid_credentials
        print("  ✓ Credentials manager")
        
        print("\n✅ Core modules import successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Import error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_database_operations():
    """Test database operations"""
    print("\nTesting database operations...")
    
    try:
        from storage.repository import ContentRepository
        
        repo = ContentRepository()
        
        # Test statistics
        stats = repo.get_statistics()
        print(f"  ✓ Statistics retrieved: {stats.get('total_items', 0)} items")
        
        # Test search (should work even with empty database)
        results = repo.search_content(days=30)
        print(f"  ✓ Search function works: {len(results)} results")
        
        print("✅ Database operations work!")
        return True
        
    except Exception as e:
        print(f"❌ Database operation error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_google_drive_modules():
    """Test Google Drive modules (without actual authentication)"""
    print("\nTesting Google Drive modules...")
    
    try:
        from fetchers.google_drive_fetcher import GoogleDriveFetcher, SUPPORTED_MIME_TYPES
        print(f"  ✓ Google Drive fetcher module loaded")
        print(f"  ✓ Supported MIME types: {len(SUPPORTED_MIME_TYPES)}")
        
        from processors.document_processor import DocumentProcessor
        print(f"  ✓ Document processor module loaded")
        
        from schedulers.background_tasks import analyze_folder
        print(f"  ✓ Background tasks module loaded")
        
        print("✅ Google Drive modules load successfully!")
        print("  (Note: Actual Google Drive operations require authentication)")
        return True
        
    except Exception as e:
        print(f"❌ Google Drive module error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Batch Aclarador - App Functionality Test")
    print("=" * 60)
    
    success = True
    
    success &= test_app_imports()
    success &= test_database_operations()
    success &= test_google_drive_modules()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ All functionality tests passed!")
        print("\nThe app structure is ready. To run the full app:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Set Google OAuth credentials in environment variables")
        print("3. Run: python app.py")
    else:
        print("❌ Some tests failed")
        sys.exit(1)

