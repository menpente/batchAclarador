#!/usr/bin/env python3
"""
Basic structure test - doesn't require all dependencies
"""

import sys
from pathlib import Path

def test_file_structure():
    """Test that all required files exist"""
    print("Testing file structure...")
    
    required_files = [
        "app.py",
        "requirements.txt",
        "config/database.py",
        "config/google_auth.py",
        "storage/repository.py",
        "fetchers/google_drive_fetcher.py",
        "processors/document_processor.py",
        "schedulers/background_tasks.py",
        "utils/logger.py",
        "utils/credentials_manager.py",
        "analyzers/analyzer_wrapper.py"
    ]
    
    missing = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing.append(file_path)
    
    if missing:
        print(f"❌ Missing files: {', '.join(missing)}")
        return False
    else:
        print("✅ All required files exist")
        return True


def test_syntax():
    """Test Python syntax of key files"""
    print("\nTesting Python syntax...")
    import py_compile
    
    files_to_check = [
        "app.py",
        "config/database.py",
        "config/google_auth.py",
        "storage/repository.py",
        "fetchers/google_drive_fetcher.py",
        "processors/document_processor.py",
        "schedulers/background_tasks.py",
        "utils/logger.py",
        "utils/credentials_manager.py"
    ]
    
    errors = []
    for file_path in files_to_check:
        try:
            py_compile.compile(file_path, doraise=True)
            print(f"  ✓ {file_path}")
        except py_compile.PyCompileError as e:
            errors.append(f"{file_path}: {e}")
            print(f"  ❌ {file_path}")
    
    if errors:
        print(f"\n❌ Syntax errors found:")
        for error in errors:
            print(f"  {error}")
        return False
    else:
        print("\n✅ All files have valid Python syntax")
        return True


def test_config_structure():
    """Test that config files can be read"""
    print("\nTesting configuration structure...")
    
    try:
        # Test requirements.txt
        with open("requirements.txt", "r") as f:
            reqs = f.read()
            if "google-api-python-client" in reqs and "gradio" in reqs:
                print("  ✓ requirements.txt looks good")
            else:
                print("  ⚠️  requirements.txt may be missing some dependencies")
        
        # Test that database schema is defined
        import ast
        with open("config/database.py", "r") as f:
            code = f.read()
            if "file_id" in code and "drive_folder_id" in code:
                print("  ✓ Database schema updated for Google Drive")
            else:
                print("  ⚠️  Database schema may not be updated")
        
        return True
    except Exception as e:
        print(f"  ❌ Error reading config: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("Batch Aclarador - Basic Structure Test")
    print("=" * 60)
    
    success = True
    
    success &= test_file_structure()
    success &= test_syntax()
    success &= test_config_structure()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ Basic structure tests passed!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Set environment variables: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET")
        print("3. Run the app: python app.py")
        sys.exit(0)
    else:
        print("❌ Some tests failed - please check the errors above")
        sys.exit(1)

