#!/usr/bin/env python3
"""
Interactive script to help set up Google OAuth credentials
"""

import os
import sys
from pathlib import Path

def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def check_env_vars():
    """Check if credentials are already set"""
    client_id = os.getenv('GOOGLE_CLIENT_ID')
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET')
    
    if client_id and client_secret:
        print("✅ Google OAuth credentials are already set!")
        print(f"   Client ID: {client_id[:30]}...")
        print(f"   Client Secret: {'*' * len(client_secret)}")
        return True
    return False

def create_env_file():
    """Create .env file with credentials"""
    print_header("Setting Up Credentials")
    
    print("Please provide your Google OAuth credentials.")
    print("If you don't have them yet, see SETUP_CREDENTIALS.md for instructions.\n")
    
    # Get Client ID
    client_id = input("Enter your Google Client ID: ").strip()
    if not client_id:
        print("❌ Client ID is required. Exiting.")
        return False
    
    # Get Client Secret
    client_secret = input("Enter your Google Client Secret: ").strip()
    if not client_secret:
        print("❌ Client Secret is required. Exiting.")
        return False
    
    # Get Redirect URI
    redirect_uri = input("Enter Redirect URI [default: http://localhost:7860/oauth/callback]: ").strip()
    if not redirect_uri:
        redirect_uri = "http://localhost:7860/oauth/callback"
    
    # Optional: Groq API Key
    print("\n(Optional) For full analysis features, you can add a Groq API key.")
    groq_key = input("Enter Groq API Key (press Enter to skip): ").strip()
    
    # Create .env file
    env_path = Path(".env")
    
    if env_path.exists():
        overwrite = input(f"\n.env file already exists. Overwrite? (y/N): ").strip().lower()
        if overwrite != 'y':
            print("❌ Cancelled. Not overwriting existing .env file.")
            return False
    
    # Write .env file
    env_content = f"""# Google OAuth Credentials
GOOGLE_CLIENT_ID={client_id}
GOOGLE_CLIENT_SECRET={client_secret}
GOOGLE_REDIRECT_URI={redirect_uri}
"""
    
    if groq_key:
        env_content += f"\n# Groq API Key (for Aclarador analysis)\nGROQ_API_KEY={groq_key}\n"
    
    try:
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        print(f"\n✅ Created .env file at {env_path.absolute()}")
        print("\n⚠️  IMPORTANT: Add .env to .gitignore to keep credentials secure!")
        
        # Check .gitignore
        gitignore_path = Path(".gitignore")
        if gitignore_path.exists():
            with open(gitignore_path, 'r') as f:
                gitignore_content = f.read()
            if '.env' not in gitignore_content:
                print("\n⚠️  .env is not in .gitignore. Adding it now...")
                with open(gitignore_path, 'a') as f:
                    f.write("\n# Environment variables with credentials\n.env\n")
                print("✅ Added .env to .gitignore")
        else:
            print("\n⚠️  No .gitignore found. Creating one with .env...")
            with open(gitignore_path, 'w') as f:
                f.write("# Environment variables with credentials\n.env\n")
            print("✅ Created .gitignore with .env")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

def create_shell_script():
    """Create a shell script to load environment variables"""
    script_content = """#!/bin/bash
# Load environment variables for Batch Aclarador

if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo "✅ Environment variables loaded from .env"
else
    echo "❌ .env file not found. Run setup_credentials.py first."
fi
"""
    
    script_path = Path("load_env.sh")
    try:
        with open(script_path, 'w') as f:
            f.write(script_content)
        script_path.chmod(0o755)  # Make executable
        print(f"✅ Created {script_path.absolute()}")
        print("   You can run: source load_env.sh")
        return True
    except Exception as e:
        print(f"⚠️  Could not create shell script: {e}")
        return False

def show_instructions():
    """Show instructions for getting credentials"""
    print_header("How to Get Google OAuth Credentials")
    
    print("""
1. Go to Google Cloud Console: https://console.cloud.google.com/
2. Create a new project (or select existing)
3. Enable Google Drive API:
   - Go to "APIs & Services" → "Library"
   - Search for "Google Drive API"
   - Click "Enable"
4. Configure OAuth Consent Screen:
   - Go to "APIs & Services" → "OAuth consent screen"
   - Choose "External"
   - Fill in app name and your email
   - Add scope: https://www.googleapis.com/auth/drive.readonly
   - Add yourself as a test user
5. Create OAuth Credentials:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Web application"
   - Name: "Batch Aclarador Web Client"
   - Add redirect URI: http://localhost:7860/oauth/callback
   - Click "Create"
   - Copy the Client ID and Client Secret

For detailed instructions, see SETUP_CREDENTIALS.md
""")

def main():
    """Main setup function"""
    print_header("Batch Aclarador - Credentials Setup")
    
    # Check if already set
    if check_env_vars():
        use_existing = input("\nUse existing credentials or set new ones? (existing/new): ").strip().lower()
        if use_existing == 'existing':
            print("✅ Using existing credentials from environment variables.")
            return
    
    # Check if .env exists
    env_path = Path(".env")
    if env_path.exists():
        print("📄 Found existing .env file")
        use_env = input("Load credentials from .env file? (Y/n): ").strip().lower()
        if use_env != 'n':
            print("\nTo use .env file, you can:")
            print("1. Install python-dotenv: pip install python-dotenv")
            print("2. Or manually load: export $(cat .env | xargs)")
            print("3. Or source the script: source load_env.sh")
            create_shell_script()
            return
    
    # Show menu
    print("\nWhat would you like to do?")
    print("1. I have credentials - set them up now")
    print("2. Show me how to get credentials")
    print("3. Exit")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == '1':
        if create_env_file():
            create_shell_script()
            print("\n✅ Setup complete!")
            print("\nNext steps:")
            print("1. Load credentials: source load_env.sh (or export from .env)")
            print("2. Run the app: python app.py")
            print("3. Authenticate via the UI")
    elif choice == '2':
        show_instructions()
        retry = input("\nDo you have credentials now? (y/N): ").strip().lower()
        if retry == 'y':
            if create_env_file():
                create_shell_script()
                print("\n✅ Setup complete!")
    else:
        print("Exiting. You can run this script again later.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

