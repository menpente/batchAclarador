"""
Document Processor
Extracts text from multiple file formats (Google Docs, PDF, Word, Text)
"""

import io
import logging
from typing import Dict, Any, Optional
from datetime import datetime

from config.google_auth import build_drive_service
from utils.credentials_manager import load_credentials

logger = logging.getLogger(__name__)

# Try importing document parsing libraries
try:
    from pypdf import PdfReader
    PDF_AVAILABLE = True
except ImportError:
    try:
        from PyPDF2 import PdfReader
        PDF_AVAILABLE = True
    except ImportError:
        PDF_AVAILABLE = False
        logger.warning("PDF library not available. Install pypdf or PyPDF2")

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logger.warning("python-docx not available. Install python-docx for Word document support")


class DocumentProcessor:
    """Process documents in multiple formats and extract text"""
    
    def __init__(self):
        """Initialize document processor"""
        self.credentials = load_credentials()
        if self.credentials:
            self.service = build_drive_service(self.credentials)
        else:
            self.service = None
            logger.warning("No Google Drive credentials - Google Docs processing unavailable")
    
    def process_file(self, file_id: str, mime_type: str, file_metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process a file and extract text content
        
        Args:
            file_id: Google Drive file ID
            mime_type: MIME type of the file
            file_metadata: Optional pre-fetched metadata
            
        Returns:
            Dictionary with extracted text and metadata
        """
        result = {
            'file_id': file_id,
            'mime_type': mime_type,
            'content_text': '',
            'word_count': 0,
            'page_count': 0,
            'processing_error': None,
            'processed_at': datetime.utcnow()
        }
        
        try:
            # Route to appropriate processor based on MIME type
            if mime_type == 'application/vnd.google-apps.document':
                result.update(self._process_google_doc(file_id))
            elif mime_type == 'application/pdf':
                result.update(self._process_pdf(file_id))
            elif mime_type in ['application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword']:
                result.update(self._process_docx(file_id))
            elif mime_type == 'text/plain':
                result.update(self._process_text(file_id))
            else:
                result['processing_error'] = f"Unsupported MIME type: {mime_type}"
                logger.warning(f"Unsupported MIME type: {mime_type}")
            
            # Calculate word count
            if result['content_text']:
                result['word_count'] = len(result['content_text'].split())
            
        except Exception as e:
            error_msg = f"Error processing file {file_id}: {str(e)}"
            logger.error(error_msg)
            result['processing_error'] = error_msg
        
        return result
    
    def _process_google_doc(self, file_id: str) -> Dict[str, Any]:
        """
        Process Google Docs file
        
        Args:
            file_id: Google Drive file ID
            
        Returns:
            Dictionary with extracted text
        """
        if not self.service:
            raise ValueError("Google Drive service not available")
        
        try:
            # Export Google Doc as plain text
            request = self.service.files().export_media(
                fileId=file_id,
                mimeType='text/plain'
            )
            
            # Download content
            from io import BytesIO
            content = BytesIO()
            downloader = self._download_file(request, content)
            content.seek(0)
            
            text = content.read().decode('utf-8')
            
            return {
                'content_text': text,
                'page_count': 0  # Google Docs doesn't have fixed pages
            }
            
        except Exception as e:
            logger.error(f"Error processing Google Doc {file_id}: {e}")
            raise
    
    def _download_file(self, request, file_handle):
        """Helper to download file with progress"""
        from googleapiclient.http import MediaIoBaseDownload
        
        downloader = MediaIoBaseDownload(file_handle, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()
        return downloader
    
    def _process_pdf(self, file_id: str) -> Dict[str, Any]:
        """
        Process PDF file
        
        Args:
            file_id: Google Drive file ID
            
        Returns:
            Dictionary with extracted text
        """
        if not PDF_AVAILABLE:
            raise ImportError("PDF library not available. Install pypdf or PyPDF2")
        
        if not self.service:
            raise ValueError("Google Drive service not available")
        
        try:
            # Download PDF file
            request = self.service.files().get_media(fileId=file_id)
            from io import BytesIO
            content = BytesIO()
            self._download_file(request, content)
            content.seek(0)
            
            # Extract text from PDF
            pdf_reader = PdfReader(content)
            text_parts = []
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num}: {e}")
                    continue
            
            text = '\n\n'.join(text_parts)
            page_count = len(pdf_reader.pages)
            
            return {
                'content_text': text,
                'page_count': page_count
            }
            
        except Exception as e:
            logger.error(f"Error processing PDF {file_id}: {e}")
            raise
    
    def _process_docx(self, file_id: str) -> Dict[str, Any]:
        """
        Process Word document (DOCX)
        
        Args:
            file_id: Google Drive file ID
            
        Returns:
            Dictionary with extracted text
        """
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx not available. Install python-docx")
        
        if not self.service:
            raise ValueError("Google Drive service not available")
        
        try:
            # Download Word file
            request = self.service.files().get_media(fileId=file_id)
            from io import BytesIO
            content = BytesIO()
            self._download_file(request, content)
            content.seek(0)
            
            # Extract text from Word document
            doc = Document(content)
            paragraphs = []
            
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text)
            
            text = '\n\n'.join(paragraphs)
            
            return {
                'content_text': text,
                'page_count': 0  # Word docs don't have fixed page count without rendering
            }
            
        except Exception as e:
            logger.error(f"Error processing Word document {file_id}: {e}")
            raise
    
    def _process_text(self, file_id: str) -> Dict[str, Any]:
        """
        Process plain text file
        
        Args:
            file_id: Google Drive file ID
            
        Returns:
            Dictionary with extracted text
        """
        if not self.service:
            raise ValueError("Google Drive service not available")
        
        try:
            # Download text file
            request = self.service.files().get_media(fileId=file_id)
            from io import BytesIO
            content = BytesIO()
            self._download_file(request, content)
            content.seek(0)
            
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            text = None
            
            for encoding in encodings:
                try:
                    content.seek(0)
                    text = content.read().decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue
            
            if text is None:
                # Fallback to utf-8 with error handling
                content.seek(0)
                text = content.read().decode('utf-8', errors='replace')
            
            return {
                'content_text': text,
                'page_count': 0
            }
            
        except Exception as e:
            logger.error(f"Error processing text file {file_id}: {e}")
            raise

