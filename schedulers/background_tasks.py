"""
Background tasks for fetching and analyzing Google Drive content
"""

import hashlib
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional, Callable

from fetchers.google_drive_fetcher import GoogleDriveFetcher
from processors.document_processor import DocumentProcessor
from analyzers.analyzer_wrapper import AclaradorAnalyzer
from storage.repository import ContentRepository

logger = logging.getLogger(__name__)


def analyze_folder(
    folder_id: str,
    file_ids: Optional[List[str]] = None,
    progress_callback: Optional[Callable[[str], None]] = None
) -> Dict[str, Any]:
    """
    Analyze files in a Google Drive folder
    
    Args:
        folder_id: Google Drive folder ID
        file_ids: Optional list of specific file IDs to process (on-demand mode)
                  If None, processes all files in folder (batch mode)
        progress_callback: Optional callback function for progress updates
        
    Returns:
        Dictionary with processing results
    """
    logger.info("=" * 60)
    logger.info("Starting Google Drive folder analysis")
    logger.info(f"Folder ID: {folder_id}")
    logger.info(f"Mode: {'On-demand' if file_ids else 'Batch'}")
    logger.info("=" * 60)

    repo = ContentRepository()
    analyzer = AclaradorAnalyzer()
    processor = DocumentProcessor()

    try:
        # Initialize fetcher
        fetcher = GoogleDriveFetcher(folder_id=folder_id)
        
        # Get files to process
        if file_ids:
            # On-demand mode: process specific files
            logger.info(f"Processing {len(file_ids)} selected files")
            files_metadata = fetcher.get_files_by_ids(file_ids)
        else:
            # Batch mode: process all files in folder
            logger.info("Processing all files in folder")
            files_metadata = fetcher.list_folder_files()

        if not files_metadata:
            logger.warning("No files found to process")
            return {
                'success': False,
                'error': 'No files found',
                'processed': 0,
                'analyzed': 0,
                'failed': 0
            }

        logger.info(f"Found {len(files_metadata)} files to process")

        total_processed = 0
        total_analyzed = 0
        total_failed = 0

        # Process each file
        for idx, file_metadata in enumerate(files_metadata, 1):
            file_id = file_metadata['file_id']
            file_name = file_metadata['file_name']
            mime_type = file_metadata['mime_type']

            try:
                if progress_callback:
                    progress_callback(f"Processing {idx}/{len(files_metadata)}: {file_name}")

                logger.info(f"[{idx}/{len(files_metadata)}] Processing: {file_name}")

                # Extract text from file
                try:
                    processing_result = processor.process_file(
                        file_id=file_id,
                        mime_type=mime_type,
                        file_metadata=file_metadata
                    )

                    if processing_result.get('processing_error'):
                        logger.error(f"Error processing file {file_name}: {processing_result['processing_error']}")
                        total_failed += 1
                        continue

                    content_text = processing_result.get('content_text', '')
                    if not content_text or len(content_text) < 50:
                        logger.warning(f"File {file_name} has insufficient text content, skipping")
                        total_failed += 1
                        continue

                except Exception as e:
                    logger.error(f"Error extracting text from {file_name}: {e}")
                    total_failed += 1
                    continue

                # Generate content hash for deduplication
                content_hash = hashlib.sha256(content_text.encode()).hexdigest()

                # Prepare content data for storage
                content_data = {
                    'file_id': file_id,
                    'content_hash': content_hash,
                    'file_name': file_name,
                    'mime_type': mime_type,
                    'content_text': content_text,
                    'drive_folder_id': folder_id,
                    'drive_folder_name': file_metadata.get('drive_folder_name', ''),
                    'file_size': file_metadata.get('file_size', 0),
                    'owner_email': file_metadata.get('owner_email', ''),
                    'file_created_at': file_metadata.get('file_created_at', datetime.utcnow()),
                    'file_modified_at': file_metadata.get('file_modified_at', datetime.utcnow()),
                    'category': file_metadata.get('category', ''),
                }

                # Insert content (handles deduplication)
                is_new = repo.insert_content(content_data)
                if not is_new:
                    logger.info(f"  → File already exists, skipping")
                    total_processed += 1
                    continue

                total_processed += 1

                # Analyze with Aclarador
                try:
                    logger.info(f"  → Analyzing text...")
                    analysis_result = analyzer.analyze(
                        content_text,
                        file_name
                    )

                    # Store analysis
                    if repo.insert_analysis(content_hash, analysis_result):
                        total_analyzed += 1
                        score = analysis_result.get('overall_score', 0)
                        logger.info(f"  → Analysis complete! Score: {score:.1f}/100")
                    else:
                        logger.error(f"  → Failed to store analysis")
                        total_failed += 1

                except Exception as e:
                    logger.error(f"Error analyzing file {file_name}: {e}")
                    import traceback
                    traceback.print_exc()
                    total_failed += 1
                    continue

            except Exception as e:
                logger.error(f"Error processing file {file_name}: {e}")
                import traceback
                traceback.print_exc()
                total_failed += 1
                continue

        # Summary
        logger.info("=" * 60)
        logger.info("Folder analysis complete!")
        logger.info(f"  Processed: {total_processed}")
        logger.info(f"  Analyzed: {total_analyzed}")
        logger.info(f"  Failed: {total_failed}")
        logger.info("=" * 60)

        return {
            'success': True,
            'processed': total_processed,
            'analyzed': total_analyzed,
            'failed': total_failed,
            'total_files': len(files_metadata)
        }

    except Exception as e:
        logger.error(f"Error in analyze_folder: {e}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'error': str(e),
            'processed': 0,
            'analyzed': 0,
            'failed': 0
        }


def analyze_single_file(file_id: str, folder_id: str) -> Dict[str, Any]:
    """
    Analyze a single file (convenience function)
    
    Args:
        file_id: Google Drive file ID
        folder_id: Google Drive folder ID
        
    Returns:
        Dictionary with processing results
    """
    return analyze_folder(folder_id, file_ids=[file_id])
