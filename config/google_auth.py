"""
Google Drive OAuth 2.0 Configuration
Handles authentication setup and scopes
"""

import os
import logging
from typing import Optional, Dict, Any
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)

# OAuth 2.0 scopes
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

# OAuth 2.0 configuration
CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID', '')
CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET', '')
REDIRECT_URI = os.getenv('GOOGLE_REDIRECT_URI', 'http://localhost:7860/oauth/callback')


def get_oauth_flow() -> Optional[Flow]:
    """
    Create OAuth 2.0 flow for authentication
    
    Returns:
        Flow object if credentials configured, None otherwise
    """
    if not CLIENT_ID or not CLIENT_SECRET:
        logger.warning("Google OAuth credentials not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET")
        return None
    
    client_config = {
        "web": {
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [REDIRECT_URI]
        }
    }
    
    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )
    
    return flow


def get_authorization_url() -> Optional[str]:
    """
    Get Google OAuth authorization URL
    
    Returns:
        Authorization URL string or None if not configured
    """
    flow = get_oauth_flow()
    if not flow:
        return None
    
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'
    )
    
    return authorization_url


def get_credentials_from_code(authorization_code: str) -> Optional[Credentials]:
    """
    Exchange authorization code for credentials
    
    Args:
        authorization_code: OAuth authorization code from callback
        
    Returns:
        Credentials object or None on error
    """
    try:
        flow = get_oauth_flow()
        if not flow:
            return None
        
        flow.fetch_token(code=authorization_code)
        credentials = flow.credentials
        
        logger.info("Successfully obtained Google Drive credentials")
        return credentials
        
    except Exception as e:
        logger.error(f"Error obtaining credentials: {e}")
        return None


def build_drive_service(credentials: Credentials):
    """
    Build Google Drive API service from credentials
    
    Args:
        credentials: OAuth credentials
        
    Returns:
        Google Drive API service object
    """
    return build('drive', 'v3', credentials=credentials)


def is_authenticated() -> bool:
    """
    Check if OAuth credentials are configured
    
    Returns:
        True if credentials are available
    """
    return bool(CLIENT_ID and CLIENT_SECRET)

