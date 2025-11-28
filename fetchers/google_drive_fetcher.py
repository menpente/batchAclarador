"""
Google Drive Fetcher
Fetches files from Google Drive folders and extracts metadata
"""

import hashlib
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse, parse_qs

from config.google_auth import build_drive_service
from utils.credentials_manager import load_credentials

logger = logging.getLogger(__name__)

# Supported file MIME types
SUPPORTED_MIME_TYPES = {
    'application/vnd.google-apps.document': 'Google Docs',
    'application/pdf': 'PDF',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'Word',
    'application/msword': 'Word',
    'text/plain': 'Text',
}


class GoogleDriveFetcher:
    """Fetch files from Google Drive folders"""
    
    def __init__(self, folder_id: str = None, folder_url: str = None):
        """
        Initialize fetcher with folder ID or URL
        
        Args:
            folder_id: Google Drive folder ID
            folder_url: Google Drive folder URL (will extract ID)
        """
        self.credentials = load_credentials()
        if not self.credentials:
            raise ValueError("No valid Google Drive credentials found. Please authenticate first.")
        
        self.service = build_drive_service(self.credentials)
        
        # Extract folder ID from URL if provided
        if folder_url and not folder_id:
            folder_id = self._extract_folder_id_from_url(folder_url)
        
        if not folder_id:
            raise ValueError("Must provide either folder_id or folder_url")
        
        self.folder_id = folder_id
        
    def _extract_folder_id_from_url(self, url: str) -> Optional[str]:
        """
        Extract folder ID from Google Drive URL
        
        Args:
            url: Google Drive folder URL
            
        Returns:
            Folder ID or None if not found
        """
        try:
            # Handle different URL formats
            # https://drive.google.com/drive/folders/FOLDER_ID
            # https://drive.google.com/open?id=FOLDER_ID
            
            parsed = urlparse(url)
            
            # Format: /drive/folders/FOLDER_ID
            if '/folders/' in parsed.path:
                parts = parsed.path.split('/folders/')
                if len(parts) > 1:
                    folder_id = parts[1].split('?')[0].split('/')[0]
                    return folder_id
            
            # Format: ?id=FOLDER_ID
            if parsed.query:
                params = parse_qs(parsed.query)
                if 'id' in params:
                    return params['id'][0]
            
            # Try direct ID (if URL is just the ID)
            if len(url) > 0 and '/' not in url:
                return url
            
            logger.warning(f"Could not extract folder ID from URL: {url}")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting folder ID from URL: {e}")
            return None
    
    def list_folder_files(self, recursive: bool = False) -> List[Dict[str, Any]]:
        """
        List all files in the folder
        
        Args:
            recursive: If True, include files in subfolders
            
        Returns:
            List of file metadata dictionaries
        """
        try:
            logger.info(f"Listing files in folder: {self.folder_id}")
            
            files = []
            page_token = None
            
            while True:
                # Query for files in folder
                query = f"'{self.folder_id}' in parents and trashed=false"
                
                # Filter to supported file types
                mime_types = " or ".join([f"mimeType='{mime}'" for mime in SUPPORTED_MIME_TYPES.keys()])
                query += f" and ({mime_types})"
                
                results = self.service.files().list(
                    q=query,
                    pageSize=100,
                    pageToken=page_token,
                    fields="nextPageToken, files(id, name, mimeType, size, createdTime, modifiedTime, owners, parents, webViewLink)"
                ).execute()
                
                items = results.get('files', [])
                files.extend(items)
                
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
            
            logger.info(f"Found {len(files)} files in folder")
            
            # Process file metadata
            processed_files = []
            for file_item in files:
                try:
                    metadata = self.get_file_metadata(file_item['id'])
                    if metadata:
                        processed_files.append(metadata)
                except Exception as e:
                    logger.error(f"Error processing file {file_item.get('id')}: {e}")
                    continue
            
            return processed_files
            
        except Exception as e:
            logger.error(f"Error listing folder files: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_file_metadata(self, file_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed metadata for a file
        
        Args:
            file_id: Google Drive file ID
            
        Returns:
            File metadata dictionary or None on error
        """
        try:
            file = self.service.files().get(
                fileId=file_id,
                fields="id, name, mimeType, size, createdTime, modifiedTime, owners, parents, webViewLink"
            ).execute()
            
            # Get folder info from parent
            folder_id = self.folder_id
            folder_name = None
            if file.get('parents'):
                parent_id = file['parents'][0]
                try:
                    parent = self.service.files().get(
                        fileId=parent_id,
                        fields="name"
                    ).execute()
                    folder_name = parent.get('name', 'Unknown')
                except:
                    folder_name = 'Unknown'
            
            # Get owner email
            owner_email = None
            if file.get('owners'):
                owner_email = file['owners'][0].get('emailAddress', '')
            
            # Parse dates
            created_at = datetime.fromisoformat(file['createdTime'].replace('Z', '+00:00')) if file.get('createdTime') else datetime.utcnow()
            modified_at = datetime.fromisoformat(file['modifiedTime'].replace('Z', '+00:00')) if file.get('modifiedTime') else datetime.utcnow()
            
            return {
                'file_id': file['id'],
                'file_name': file.get('name', 'Untitled'),
                'mime_type': file.get('mimeType', ''),
                'file_size': int(file.get('size', 0)) if file.get('size') else 0,
                'drive_folder_id': folder_id,
                'drive_folder_name': folder_name,
                'owner_email': owner_email,
                'file_created_at': created_at,
                'file_modified_at': modified_at,
                'web_view_link': file.get('webViewLink', ''),
            }
            
        except Exception as e:
            logger.error(f"Error getting file metadata for {file_id}: {e}")
            return None
    
    def get_files_by_ids(self, file_ids: List[str]) -> List[Dict[str, Any]]:
        """
        Get metadata for specific files by their IDs
        
        Args:
            file_ids: List of Google Drive file IDs
            
        Returns:
            List of file metadata dictionaries
        """
        files = []
        for file_id in file_ids:
            try:
                metadata = self.get_file_metadata(file_id)
                if metadata:
                    files.append(metadata)
            except Exception as e:
                logger.error(f"Error getting file {file_id}: {e}")
                continue
        
        return files
    
    @staticmethod
    def extract_folder_id(url_or_id: str) -> Optional[str]:
        """
        Static method to extract folder ID from URL or return ID if already an ID
        
        Args:
            url_or_id: Google Drive URL or folder ID
            
        Returns:
            Folder ID or None
        """
        try:
            # Handle different URL formats
            from urllib.parse import urlparse, parse_qs
            
            parsed = urlparse(url_or_id)
            
            # Format: /drive/folders/FOLDER_ID
            if '/folders/' in parsed.path:
                parts = parsed.path.split('/folders/')
                if len(parts) > 1:
                    folder_id = parts[1].split('?')[0].split('/')[0]
                    return folder_id
            
            # Format: ?id=FOLDER_ID
            if parsed.query:
                params = parse_qs(parsed.query)
                if 'id' in params:
                    return params['id'][0]
            
            # Try direct ID (if URL is just the ID)
            if len(url_or_id) > 0 and '/' not in url_or_id:
                return url_or_id
            
            return None
        except:
            # If parsing fails, assume it's already an ID
            return url_or_id

