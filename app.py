"""
Batch Aclarador - Google Drive Folder Analyzer
Main Gradio application for analyzing plain language in Google Drive folders
"""

import gradio as gr
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import logging
import os

# Try to load .env file if python-dotenv is installed
try:
    from dotenv import load_dotenv
    load_dotenv()
    logger = logging.getLogger(__name__)
    logger.info("Loaded environment variables from .env file")
except ImportError:
    # python-dotenv not installed, continue without it
    pass

# Import our modules
from config.database import init_storage, CONTENT_ITEMS_PATH, CLARITY_ANALYSES_PATH
from config.google_auth import get_authorization_url, is_authenticated, get_credentials_from_code
from storage.repository import ContentRepository
from schedulers.background_tasks import analyze_folder
from fetchers.google_drive_fetcher import GoogleDriveFetcher, SUPPORTED_MIME_TYPES
from utils.logger import setup_logging
from utils.credentials_manager import has_valid_credentials, delete_credentials

# Setup
setup_logging()
logger = logging.getLogger(__name__)

# Initialize storage (parquet files)
init_storage()

# Initialize repository
repo = ContentRepository()

# Store authentication state
auth_state = gr.State(value={"authenticated": False, "folder_id": None})


# ============================================
# Authentication Functions
# ============================================

def check_auth_status():
    """Check if user is authenticated"""
    authenticated = has_valid_credentials()
    return {
        "authenticated": authenticated,
        "message": "✅ Connected to Google Drive" if authenticated else "❌ Not connected. Please authenticate."
    }


def get_auth_url():
    """Get OAuth authorization URL"""
    try:
        if not is_authenticated():
            return "❌ Google OAuth not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET environment variables."
        
        auth_url = get_authorization_url()
        if auth_url:
            return f"🔗 Please visit this URL to authenticate:\n\n{auth_url}\n\nThen paste the authorization code below."
        else:
            return "❌ Failed to generate authorization URL"
    except Exception as e:
        logger.error(f"Error getting auth URL: {e}")
        return f"❌ Error: {str(e)}"


def handle_oauth_callback(auth_code: str):
    """Handle OAuth callback with authorization code"""
    try:
        if not auth_code or not auth_code.strip():
            return "❌ Please provide an authorization code"
        
        credentials = get_credentials_from_code(auth_code.strip())
        if credentials:
            from utils.credentials_manager import save_credentials
            save_credentials(credentials)
            return "✅ Successfully authenticated with Google Drive!"
        else:
            return "❌ Failed to authenticate. Please try again."
    except Exception as e:
        logger.error(f"Error in OAuth callback: {e}")
        return f"❌ Error: {str(e)}"


def logout():
    """Logout and clear credentials"""
    try:
        delete_credentials()
        return "✅ Logged out successfully"
    except Exception as e:
        return f"❌ Error logging out: {str(e)}"


# ============================================
# Folder & File Browser Functions
# ============================================

def list_folder_files(folder_url_or_id: str):
    """List files in a Google Drive folder"""
    try:
        if not has_valid_credentials():
            return pd.DataFrame({"Error": ["Please authenticate with Google Drive first"]}), None
        
        if not folder_url_or_id or not folder_url_or_id.strip():
            return pd.DataFrame({"Message": ["Please enter a folder URL or ID"]}), None
        
        # Extract folder ID
        folder_id = GoogleDriveFetcher.extract_folder_id(folder_url_or_id.strip())
        if not folder_id:
            return pd.DataFrame({"Error": ["Invalid folder URL or ID"]}), None
        
        # Fetch files
        fetcher = GoogleDriveFetcher(folder_id=folder_id)
        files = fetcher.list_folder_files()
        
        if not files:
            return pd.DataFrame({"Message": ["No supported files found in this folder"]}), folder_id
        
        # Format for display
        df = pd.DataFrame([
            {
                'File Name': f['file_name'],
                'Type': SUPPORTED_MIME_TYPES.get(f.get('mime_type', ''), f.get('mime_type', 'Unknown')),
                'Size (KB)': f"{f.get('file_size', 0) / 1024:.1f}" if f.get('file_size') else "N/A",
                'Modified': f['file_modified_at'].strftime('%Y-%m-%d') if f.get('file_modified_at') else "N/A",
                'File ID': f['file_id']
            }
            for f in files
        ])
        
        return df, folder_id
        
    except Exception as e:
        logger.error(f"Error listing folder files: {e}")
        return pd.DataFrame({"Error": [str(e)]}), None


# ============================================
# Dashboard Functions
# ============================================

def get_dashboard_stats():
    """Get overall statistics for dashboard"""
    try:
        stats = repo.get_statistics()
        
        return {
            "📊 Total Files": f"{stats.get('total_items', 0):,}",
            "✅ Analyzed": f"{stats.get('analyzed_items', 0):,}",
            "📈 Avg Clarity Score": f"{stats.get('avg_clarity', 0):.1f}/100",
            "📅 Date Range": f"{stats.get('date_range', 'N/A')}"
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return {"Error": str(e)}


def get_clarity_distribution():
    """Get clarity score distribution chart"""
    try:
        df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

        if df_analyses.empty:
            return None

        # Create score ranges
        def score_to_range(score):
            if pd.isna(score):
                return 'Not Analyzed'
            if score < 30:
                return '0-29 (Poor)'
            elif score < 50:
                return '30-49 (Fair)'
            elif score < 70:
                return '50-69 (Good)'
            elif score < 90:
                return '70-89 (Very Good)'
            else:
                return '90-100 (Excellent)'

        df_analyses['score_range'] = df_analyses['overall_score'].apply(score_to_range)
        df = df_analyses.groupby('score_range').size().reset_index(name='count')

        fig = px.bar(
            df,
            x='score_range',
            y='count',
            title='Clarity Score Distribution',
            labels={'score_range': 'Score Range', 'count': 'Number of Files'},
            color='count',
            color_continuous_scale='RdYlGn'
        )

        return fig

    except Exception as e:
        logger.error(f"Error creating distribution chart: {e}")
        return None


def get_files_by_type():
    """Get file count by type"""
    try:
        df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
        
        if df_content.empty:
            return None
        
        # Count by MIME type
        type_counts = df_content['mime_type'].value_counts().reset_index()
        type_counts.columns = ['mime_type', 'count']
        type_counts['file_type'] = type_counts['mime_type'].map(
            lambda x: SUPPORTED_MIME_TYPES.get(x, x)
        )
        
        fig = px.pie(
            type_counts,
            values='count',
            names='file_type',
            title='Files by Type'
        )
        
        return fig
        
    except Exception as e:
        logger.error(f"Error creating type chart: {e}")
        return None


def get_content_timeline():
    """Get content analyzed over time"""
    try:
        df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
        df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

        if df_content.empty:
            return None

        # Merge
        date_col = 'file_created_at' if 'file_created_at' in df_content.columns else 'fetched_at'
        df = df_content.merge(
            df_analyses[['content_hash', 'overall_score']],
            on='content_hash',
            how='left'
        )

        # Filter last 30 days
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col])
            cutoff = datetime.utcnow() - timedelta(days=30)
            df = df[df[date_col] >= cutoff]

            if df.empty:
                return None

            # Group by date
            df['date'] = df[date_col].dt.date
            grouped = df.groupby('date').agg({
                'content_hash': 'count',
                'overall_score': 'mean'
            }).reset_index()
            grouped.columns = ['date', 'count', 'avg_score']

            fig = go.Figure()

            # Add file count line
            fig.add_trace(go.Scatter(
                x=grouped['date'],
                y=grouped['count'],
                name='Files Analyzed',
                yaxis='y1',
                line=dict(color='blue')
            ))

            # Add average clarity line
            fig.add_trace(go.Scatter(
                x=grouped['date'],
                y=grouped['avg_score'],
                name='Avg Clarity Score',
                yaxis='y2',
                line=dict(color='green')
            ))

            fig.update_layout(
                title='Files Analyzed Over Time (Last 30 Days)',
                xaxis=dict(title='Date'),
                yaxis=dict(title='Files Analyzed', side='left'),
                yaxis2=dict(title='Avg Clarity Score', side='right', overlaying='y'),
                hovermode='x unified'
            )

            return fig

        return None

    except Exception as e:
        logger.error(f"Error creating timeline: {e}")
        return None


# ============================================
# Content Browser Functions
# ============================================

def search_files(days=30, folder_id=None, mime_type=None, min_clarity=0, max_clarity=100, search_text=""):
    """Search and filter files"""
    try:
        results = repo.search_content(
            days=days,
            folder_id=folder_id,
            mime_type=mime_type,
            min_clarity=min_clarity,
            max_clarity=max_clarity,
            search_text=search_text
        )
        
        if not results:
            return pd.DataFrame({"Message": ["No results found"]})
        
        # Format for display
        df = pd.DataFrame([
            {
                'File Name': r['file_name'][:60] + '...' if len(r['file_name']) > 60 else r['file_name'],
                'Type': SUPPORTED_MIME_TYPES.get(r.get('mime_type', ''), r.get('mime_type', 'Unknown')),
                'Date': r['date'].strftime('%Y-%m-%d') if hasattr(r['date'], 'strftime') else str(r['date']),
                'Clarity': f"{r.get('clarity_score', 0):.0f}",
                'File ID': r['file_id']
            }
            for r in results
        ])
        
        return df
        
    except Exception as e:
        logger.error(f"Error searching files: {e}")
        return pd.DataFrame({"Error": [str(e)]})


def get_file_details(file_id: str):
    """Get detailed view of file analysis"""
    try:
        content = repo.get_file_analysis(file_id)
        
        if not content:
            return "File not found or not analyzed yet"
        
        suggestions = content.get('suggestions', [])
        if isinstance(suggestions, str):
            try:
                import ast
                suggestions = ast.literal_eval(suggestions)
            except:
                suggestions = []
        
        details = f"""
# {content['file_name']}

**Type**: {SUPPORTED_MIME_TYPES.get(content.get('mime_type', ''), content.get('mime_type', 'Unknown'))}
**Folder ID**: {content.get('folder_id', 'N/A')}
**Owner**: {content.get('owner_email', 'N/A')}
**Created**: {content.get('file_created_at', 'N/A')}
**Modified**: {content.get('file_modified_at', 'N/A')}

## Clarity Analysis
- **Overall Score**: {content.get('clarity_score', 0):.1f}/100
- **Readability**: {content.get('readability_score', 0):.1f}/100
- **Complexity**: {content.get('complexity_score', 0):.1f}/100

## Content Preview
{content.get('content_text', 'N/A')[:500]}...

## Improvement Suggestions
{chr(10).join(['- ' + str(s) for s in suggestions[:10]]) if suggestions else 'No suggestions available'}
"""
        
        return details
        
    except Exception as e:
        logger.error(f"Error getting file details: {e}")
        return f"Error: {str(e)}"


# ============================================
# Processing Functions
# ============================================

def process_folder(folder_url_or_id: str, file_ids: list, processing_mode: str):
    """Process files in a folder"""
    try:
        if not has_valid_credentials():
            return "❌ Please authenticate with Google Drive first"
        
        if not folder_url_or_id or not folder_url_or_id.strip():
            return "❌ Please provide a folder URL or ID"
        
        # Extract folder ID
        folder_id = GoogleDriveFetcher.extract_folder_id(folder_url_or_id.strip())
        if not folder_id:
            return "❌ Invalid folder URL or ID"
        
        # Determine which files to process
        files_to_process = None
        if processing_mode == "On-demand (Selected Files)" and file_ids and len(file_ids) > 0:
            files_to_process = file_ids
            logger.info(f"Processing {len(file_ids)} selected files in on-demand mode")
        else:
            logger.info(f"Processing all files in batch mode")
        
        # Process folder
        result = analyze_folder(folder_id=folder_id, file_ids=files_to_process)
        
        if result.get('success'):
            return f"✅ Processing complete!\n\nProcessed: {result.get('processed', 0)}\nAnalyzed: {result.get('analyzed', 0)}\nFailed: {result.get('failed', 0)}"
        else:
            return f"❌ Error: {result.get('error', 'Unknown error')}"
            
    except Exception as e:
        logger.error(f"Error processing folder: {e}")
        import traceback
        traceback.print_exc()
        return f"❌ Error: {str(e)}"


# ============================================
# Analytics Functions
# ============================================

def get_low_clarity_files(threshold=50):
    """Get files below clarity threshold"""
    try:
        items = repo.get_low_clarity_items(threshold)
        
        if not items:
            return pd.DataFrame({"Message": ["No low clarity files found"]})
        
        df = pd.DataFrame([
            {
                'File Name': i['file_name'][:60] + '...' if len(i['file_name']) > 60 else i['file_name'],
                'Score': f"{i['clarity_score']:.0f}",
                'Date': i['date'].strftime('%Y-%m-%d') if hasattr(i['date'], 'strftime') else str(i['date']),
                'Type': SUPPORTED_MIME_TYPES.get(i.get('mime_type', ''), 'Unknown'),
                'Main Issues': ', '.join(str(x) for x in (i.get('issues', [])[:3] if isinstance(i.get('issues'), list) else []))
            }
            for i in items
        ])
        
        return df
        
    except Exception as e:
        logger.error(f"Error getting low clarity files: {e}")
        return pd.DataFrame({"Error": [str(e)]})


def export_data(format='csv'):
    """Export data to file"""
    try:
        df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
        df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

        # Merge
        df = df_content.merge(
            df_analyses[['content_hash', 'overall_score', 'readability_score',
                        'complexity_score', 'jargon_count']],
            on='content_hash',
            how='left'
        )

        # Select and rename columns
        cols_to_keep = ['file_name', 'mime_type', 'drive_folder_id', 'owner_email']
        date_col = 'file_created_at' if 'file_created_at' in df.columns else 'fetched_at'
        if date_col in df.columns:
            cols_to_keep.append(date_col)
        
        cols_to_keep.extend(['overall_score', 'readability_score', 'complexity_score', 'jargon_count'])
        df = df[[c for c in cols_to_keep if c in df.columns]]

        # Rename
        df.columns = [c.replace('file_created_at', 'created_at').replace('fetched_at', 'date') for c in df.columns]
        df.columns = [c.replace('overall_score', 'clarity_score') for c in df.columns]

        # Sort
        if 'date' in df.columns or 'created_at' in df.columns:
            sort_col = 'date' if 'date' in df.columns else 'created_at'
            df = df.sort_values(sort_col, ascending=False)

        # Save to file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"batch_aclarador_{timestamp}.{format}"

        if format == 'csv':
            df.to_csv(filename, index=False)
        elif format == 'json':
            df.to_json(filename, orient='records', date_format='iso')

        return f"✅ Data exported to {filename}"

    except Exception as e:
        logger.error(f"Error exporting data: {e}")
        return f"❌ Error: {str(e)}"


# ============================================
# Settings Functions
# ============================================

def get_database_stats():
    """Get storage statistics"""
    try:
        import os
        from config.database import DATA_DIR

        # Count records in parquet files
        df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
        df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

        stats = {
            'Files Stored': len(df_content),
            'Analyses': len(df_analyses),
        }

        # Calculate total storage size
        total_size = 0
        for file in [CONTENT_ITEMS_PATH, CLARITY_ANALYSES_PATH]:
            if os.path.exists(file):
                total_size += os.path.getsize(file)

        size_mb = total_size / (1024 * 1024)
        stats['Storage Size'] = f"{size_mb:.2f} MB"
        stats['Storage Type'] = "Parquet files"
        stats['Storage Location'] = str(DATA_DIR)

        return stats

    except Exception as e:
        logger.error(f"Error getting storage stats: {e}")
        return {"Error": "Could not retrieve stats"}


# ============================================
# Build Gradio Interface
# ============================================

# Custom CSS for better styling
custom_css = """
.gradio-container {
    font-family: 'IBM Plex Sans', sans-serif;
}
.gr-button-primary {
    background: linear-gradient(90deg, #4b6cb7 0%, #182848 100%) !important;
    border: none !important;
}
"""

with gr.Blocks(css=custom_css, title="Batch Aclarador", theme=gr.themes.Soft()) as demo:
    
    # Header
    gr.Markdown("""
    # 📁 Batch Aclarador
    ### Analyze plain language usage in Google Drive folders
    
    **Free and open-source** | Powered by Hugging Face Spaces 🤗
    """)
    
    # ============================================
    # Tab 1: Connect & Select
    # ============================================
    with gr.Tab("🔗 Connect & Select"):
        gr.Markdown("### Google Drive Authentication")
        
        auth_status = gr.JSON(label="Authentication Status")
        check_auth_btn = gr.Button("🔍 Check Connection", variant="secondary")
        check_auth_btn.click(check_auth_status, outputs=auth_status)
        
        gr.Markdown("### Authenticate")
        
        with gr.Row():
            get_auth_url_btn = gr.Button("🔗 Get Authorization URL", variant="primary")
            auth_url_display = gr.Textbox(label="Authorization URL", lines=5, interactive=False)
        
        get_auth_url_btn.click(get_auth_url, outputs=auth_url_display)
        
        auth_code_input = gr.Textbox(label="Authorization Code", placeholder="Paste the authorization code here")
        auth_submit_btn = gr.Button("✅ Submit Authorization Code", variant="primary")
        auth_result = gr.Textbox(label="Authentication Result", interactive=False)
        
        auth_submit_btn.click(handle_oauth_callback, inputs=auth_code_input, outputs=auth_result)
        
        logout_btn = gr.Button("🚪 Logout", variant="stop")
        logout_result = gr.Textbox(label="Logout Result", interactive=False)
        logout_btn.click(logout, outputs=logout_result)
        
        gr.Markdown("---")
        gr.Markdown("### Select Folder")
        
        folder_input = gr.Textbox(
            label="Google Drive Folder URL or ID",
            placeholder="https://drive.google.com/drive/folders/... or folder ID"
        )
        
        list_files_btn = gr.Button("📋 List Files", variant="primary")
        
        files_table = gr.Dataframe(
            label="Files in Folder",
            interactive=False,
            wrap=True
        )
        
        folder_id_state = gr.State(value=None)
        
        def update_files_table(files_df, folder_id_val):
            """Update file list and extract file IDs for selection"""
            if files_df is None or len(files_df) == 0:
                return gr.update(choices=[], visible=False), folder_id_val
            if 'File ID' not in files_df.columns:
                return gr.update(choices=[], visible=False), folder_id_val
            
            # Create choices for checkbox group (File Name - File ID)
            choices = [
                f"{row['File Name']} ({row['File ID'][:8]}...)"
                for _, row in files_df.iterrows()
            ]
            # Store file IDs in a way we can retrieve them
            return gr.update(choices=choices, visible=True), folder_id_val
        
        list_files_btn.click(
            list_folder_files,
            inputs=[folder_input],
            outputs=[files_table, folder_id_state]
        ).then(
            lambda df, fid: update_files_table(df, fid),
            inputs=[files_table, folder_id_state],
            outputs=[selected_files, folder_id_state]
        )
        
        gr.Markdown("---")
        gr.Markdown("### Process Files")
        
        processing_mode = gr.Radio(
            ["Batch (All Files)", "On-demand (Selected Files)"],
            value="Batch (All Files)",
            label="Processing Mode"
        )
        
        selected_files = gr.Checkboxgroup(
            label="Select Files (for On-demand mode)",
            visible=False
        )
        
        def update_file_selection_mode(mode, files_df):
            if mode == "On-demand (Selected Files)" and files_df is not None and len(files_df) > 0:
                if 'File ID' in files_df.columns:
                    choices = [
                        f"{row['File Name']} ({row['File ID'][:8]}...)"
                        for _, row in files_df.iterrows()
                    ]
                    return gr.update(choices=choices, visible=True)
            return gr.update(visible=False)
        
        processing_mode.change(
            update_file_selection_mode,
            inputs=[processing_mode, files_table],
            outputs=[selected_files]
        )
        
        process_btn = gr.Button("🚀 Analyze Folder", variant="primary")
        process_result = gr.Textbox(label="Processing Result", lines=5)
        
        def process_files_wrapper(folder_url, mode, selected_file_labels, files_table_df):
            # Extract file IDs from selected files or table
            file_ids = None
            if mode == "On-demand (Selected Files)":
                if files_table_df is not None and len(files_table_df) > 0 and 'File ID' in files_table_df.columns:
                    # Extract file IDs from selected labels
                    if selected_file_labels:
                        # Find file IDs for selected files
                        file_ids = []
                        for label in selected_file_labels:
                            # Extract the file ID from label (format: "File Name (ID...)")
                            for _, row in files_table_df.iterrows():
                                label_match = f"{row['File Name']} ({row['File ID'][:8]}...)"
                                if label == label_match:
                                    file_ids.append(row['File ID'])
                                    break
            
            return process_folder(folder_url, file_ids, mode)
        
        process_btn.click(
            process_files_wrapper,
            inputs=[folder_input, processing_mode, selected_files, files_table],
            outputs=process_result
        )
        
        # Load auth status on page load
        demo.load(check_auth_status, outputs=auth_status)
    
    # ============================================
    # Tab 2: Dashboard
    # ============================================
    with gr.Tab("📊 Dashboard"):
        gr.Markdown("### Overview Statistics")
        
        stats_display = gr.JSON(label="Statistics")
        refresh_stats_btn = gr.Button("🔄 Refresh Statistics", variant="primary")
        refresh_stats_btn.click(get_dashboard_stats, outputs=stats_display)
        
        gr.Markdown("### Visualizations")
        
        with gr.Row():
            distribution_chart = gr.Plot(label="Clarity Score Distribution")
            type_chart = gr.Plot(label="Files by Type")
        
        timeline_chart = gr.Plot(label="Analysis Timeline")
        
        refresh_charts_btn = gr.Button("🔄 Refresh Charts", variant="secondary")
        
        def refresh_all_charts():
            return (
                get_clarity_distribution(),
                get_files_by_type(),
                get_content_timeline()
            )
        
        refresh_charts_btn.click(
            refresh_all_charts,
            outputs=[distribution_chart, type_chart, timeline_chart]
        )
        
        # Load initial data
        demo.load(get_dashboard_stats, outputs=stats_display)
        demo.load(refresh_all_charts, outputs=[distribution_chart, type_chart, timeline_chart])
    
    # ============================================
    # Tab 3: Browse Files
    # ============================================
    with gr.Tab("📝 Browse Files"):
        gr.Markdown("### Search and Filter Files")
        
        with gr.Row():
            days_slider = gr.Slider(1, 365, value=30, step=1, label="Last N Days")
            mime_type_dropdown = gr.Dropdown(
                ["All"] + list(SUPPORTED_MIME_TYPES.values()),
                value="All",
                label="File Type"
            )
        
        with gr.Row():
            min_clarity = gr.Slider(0, 100, value=0, label="Min Clarity Score")
            max_clarity = gr.Slider(0, 100, value=100, label="Max Clarity Score")
        
        search_box = gr.Textbox(label="Search File Name", placeholder="Enter file name keywords...")
        
        search_btn = gr.Button("🔍 Search", variant="primary")
        
        results_table = gr.Dataframe(
            label="Search Results",
            interactive=False,
            wrap=True
        )
        
        def search_files_wrapper(days, mime_type, min_clarity, max_clarity, search_text):
            mime_type_filter = None if mime_type == "All" else [
                k for k, v in SUPPORTED_MIME_TYPES.items() if v == mime_type
            ][0] if mime_type in SUPPORTED_MIME_TYPES.values() else None
            return search_files(days, None, mime_type_filter, min_clarity, max_clarity, search_text)
        
        search_btn.click(
            search_files_wrapper,
            inputs=[days_slider, mime_type_dropdown, min_clarity, max_clarity, search_box],
            outputs=results_table
        )
        
        gr.Markdown("### File Details")
        
        file_id_input = gr.Textbox(label="File ID", placeholder="Enter file ID from search results")
        get_details_btn = gr.Button("📄 Get File Details", variant="secondary")
        file_details = gr.Markdown(label="File Analysis Details")
        
        get_details_btn.click(get_file_details, inputs=file_id_input, outputs=file_details)
        
        # Load initial results
        demo.load(
            lambda: search_files(30, None, None, 0, 100, ""),
            outputs=results_table
        )
    
    # ============================================
    # Tab 4: Analytics
    # ============================================
    with gr.Tab("📈 Analytics"):
        gr.Markdown("### Low Clarity Files")
        
        threshold_slider = gr.Slider(0, 100, value=50, label="Clarity Threshold")
        get_low_clarity_btn = gr.Button("Get Low Clarity Files", variant="primary")
        
        low_clarity_table = gr.Dataframe(label="Files Below Threshold")
        
        get_low_clarity_btn.click(
            get_low_clarity_files,
            inputs=threshold_slider,
            outputs=low_clarity_table
        )
        
        gr.Markdown("### Export Data")
        
        export_format = gr.Radio(["csv", "json"], value="csv", label="Export Format")
        export_btn = gr.Button("📥 Export Data", variant="secondary")
        export_status = gr.Textbox(label="Export Status")
        
        export_btn.click(
            export_data,
            inputs=export_format,
            outputs=export_status
        )
    
    # ============================================
    # Tab 5: Settings
    # ============================================
    with gr.Tab("⚙️ Settings"):
        gr.Markdown("### Database Statistics")
        
        db_stats_display = gr.JSON(label="Database Info")
        refresh_db_stats_btn = gr.Button("🔄 Refresh Database Stats")
        
        refresh_db_stats_btn.click(get_database_stats, outputs=db_stats_display)
        
        # Load initial data
        demo.load(get_database_stats, outputs=db_stats_display)
    
    # Footer
    gr.Markdown("""
    ---
    **Built with**: Python 🐍 | Gradio 🎨 | Aclarador 📝 | Google Drive API 📁
    """)


# ============================================
# Launch App
# ============================================
if __name__ == "__main__":
    logger.info("Starting Batch Aclarador")
    demo.launch(
        share=False,
        server_name="0.0.0.0",
        server_port=7860,
        show_error=True
    )
