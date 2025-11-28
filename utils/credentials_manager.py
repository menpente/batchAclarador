"""
Credentials Manager for Google Drive OAuth
Handles credential storage, refresh, and retrieval
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError

logger = logging.getLogger(__name__)

# Credentials storage path
CREDENTIALS_DIR = Path(__file__).parent.parent / '.credentials'
CREDENTIALS_FILE = CREDENTIALS_DIR / 'google_drive_credentials.json'
CREDENTIALS_DIR.mkdir(exist_ok=True)


def save_credentials(credentials: Credentials) -> bool:
    """
    Save credentials to file
    
    Args:
        credentials: OAuth credentials to save
        
    Returns:
        True if successful, False otherwise
    """
    try:
        creds_dict = {
            'token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes
        }
        
        with open(CREDENTIALS_FILE, 'w') as f:
            json.dump(creds_dict, f)
        
        # Set restrictive permissions (Unix only)
        try:
            os.chmod(CREDENTIALS_FILE, 0o600)
        except OSError:
            pass  # Windows doesn't support chmod the same way
        
        logger.info(f"Credentials saved to {CREDENTIALS_FILE}")
        return True
        
    except Exception as e:
        logger.error(f"Error saving credentials: {e}")
        return False


def load_credentials() -> Optional[Credentials]:
    """
    Load credentials from file
    
    Returns:
        Credentials object or None if not found/invalid
    """
    if not CREDENTIALS_FILE.exists():
        logger.debug("No saved credentials found")
        return None
    
    try:
        with open(CREDENTIALS_FILE, 'r') as f:
            creds_dict = json.load(f)
        
        credentials = Credentials(
            token=creds_dict.get('token'),
            refresh_token=creds_dict.get('refresh_token'),
            token_uri=creds_dict.get('token_uri', 'https://oauth2.googleapis.com/token'),
            client_id=creds_dict.get('client_id'),
            client_secret=creds_dict.get('client_secret'),
            scopes=creds_dict.get('scopes', [])
        )
        
        # Check if token needs refresh
        if credentials.expired and credentials.refresh_token:
            logger.info("Refreshing expired credentials")
            try:
                credentials.refresh(Request())
                save_credentials(credentials)  # Save refreshed token
            except RefreshError as e:
                logger.error(f"Error refreshing credentials: {e}")
                return None
        
        logger.info("Credentials loaded successfully")
        return credentials
        
    except Exception as e:
        logger.error(f"Error loading credentials: {e}")
        return None


def delete_credentials() -> bool:
    """
    Delete saved credentials
    
    Returns:
        True if successful, False otherwise
    """
    try:
        if CREDENTIALS_FILE.exists():
            CREDENTIALS_FILE.unlink()
            logger.info("Credentials deleted")
        return True
    except Exception as e:
        logger.error(f"Error deleting credentials: {e}")
        return False


def has_valid_credentials() -> bool:
    """
    Check if valid credentials exist
    
    Returns:
        True if valid credentials are available
    """
    creds = load_credentials()
    if not creds:
        return False
    
    # Check if credentials are valid
    if creds.expired:
        if creds.refresh_token:
            try:
                creds.refresh(Request())
                save_credentials(creds)
                return True
            except RefreshError:
                return False
        return False
    
    return True

