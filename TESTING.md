# Testing Guide for Batch Aclarador

This guide explains how to test the Batch Aclarador application.

## Quick Structure Test

Run the basic structure test (no dependencies required):

```bash
python3 test_basic.py
```

This verifies:
- All required files exist
- Python syntax is valid
- Configuration files are structured correctly

## Full Testing Setup

### 1. Create Virtual Environment

```bash
cd batchAclarador
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- Gradio (web UI framework)
- Google API libraries (for Drive access)
- Document processing libraries (PDF, Word)
- Data analysis libraries (Pandas, Plotly)
- Aclarador dependencies (Groq API)

### 3. Set Up Google OAuth Credentials

#### Option A: Environment Variables

```bash
export GOOGLE_CLIENT_ID="your-client-id"
export GOOGLE_CLIENT_SECRET="your-client-secret"
export GOOGLE_REDIRECT_URI="http://localhost:7860/oauth/callback"
```

#### Option B: Create `.env` File

Create a `.env` file in the project root:

```
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:7860/oauth/callback
GROQ_API_KEY=your-groq-api-key
```

### 4. Get Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Google Drive API
4. Go to "Credentials" → "Create Credentials" → "OAuth client ID"
5. Choose "Web application"
6. Add authorized redirect URI: `http://localhost:7860/oauth/callback`
7. Copy the Client ID and Client Secret

### 5. Test Module Imports

```bash
python3 test_imports.py
```

### 6. Run the Application

```bash
python app.py
```

The app will start on `http://localhost:7860`

## Testing Scenarios

### Scenario 1: Test Authentication

1. Start the app
2. Go to "Connect & Select" tab
3. Click "Get Authorization URL"
4. Copy the URL and open in browser
5. Authorize the app
6. Copy the authorization code
7. Paste in the app and submit
8. Verify "✅ Connected to Google Drive" message

### Scenario 2: Test Folder Listing

1. Ensure you're authenticated
2. Enter a Google Drive folder URL or ID
3. Click "List Files"
4. Verify files appear in the table

### Scenario 3: Test Batch Processing

1. List files in a folder
2. Select "Batch (All Files)" mode
3. Click "Analyze Folder"
4. Wait for processing to complete
5. Check "Dashboard" tab for results

### Scenario 4: Test On-Demand Processing

1. List files in a folder
2. Select "On-demand (Selected Files)" mode
3. Check specific files you want to analyze
4. Click "Analyze Folder"
5. Verify only selected files are processed

### Scenario 5: Test File Browsing

1. Go to "Browse Files" tab
2. Set filters (days, file type, clarity score)
3. Click "Search"
4. Verify filtered results appear

### Scenario 6: Test Analytics

1. Go to "Analytics" tab
2. Set clarity threshold
3. Click "Get Low Clarity Files"
4. Verify files below threshold are listed
5. Test data export (CSV/JSON)

## Troubleshooting

### Issue: "No module named 'gradio'"

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
```

### Issue: "Google OAuth not configured"

**Solution**: Set environment variables:
```bash
export GOOGLE_CLIENT_ID="your-id"
export GOOGLE_CLIENT_SECRET="your-secret"
```

### Issue: "No valid Google Drive credentials found"

**Solution**: 
1. Ensure OAuth credentials are set
2. Authenticate via the UI ("Connect & Select" tab)
3. Check that credentials file exists in `.credentials/` directory

### Issue: "Invalid folder URL or ID"

**Solution**: 
- Use full URL: `https://drive.google.com/drive/folders/FOLDER_ID`
- Or just the folder ID: `FOLDER_ID`
- Ensure the folder is accessible with your Google account

### Issue: "Error processing file"

**Solution**:
- Check file format is supported (Google Docs, PDF, Word, Text)
- Ensure file is not corrupted
- Check file permissions in Google Drive

## Expected File Structure

```
batchAclarador/
├── app.py                          # Main application
├── requirements.txt                # Dependencies
├── test_basic.py                   # Basic structure test
├── test_imports.py                 # Import test
├── test_app.py                     # App functionality test
├── config/
│   ├── database.py                 # Database schema
│   └── google_auth.py              # OAuth configuration
├── fetchers/
│   └── google_drive_fetcher.py     # Drive file fetcher
├── processors/
│   └── document_processor.py       # Multi-format processor
├── storage/
│   └── repository.py               # Data repository
├── schedulers/
│   └── background_tasks.py         # Processing tasks
├── utils/
│   ├── logger.py                   # Logging
│   └── credentials_manager.py      # Token management
├── data/                           # Data storage (created automatically)
└── .credentials/                   # OAuth tokens (created automatically)
```

## Database Testing

The app uses Parquet files for storage. Check:

```python
from config.database import DATA_DIR
print(f"Data stored in: {DATA_DIR}")
```

Files:
- `content_items.parquet` - File metadata
- `clarity_analyses.parquet` - Analysis results

## Next Steps

After testing:

1. **Review Results**: Check dashboard statistics
2. **Export Data**: Use Analytics tab to export results
3. **Optimize**: Adjust processing settings if needed
4. **Deploy**: Ready for Hugging Face Spaces or other hosting

## Notes

- The app processes files asynchronously
- Large folders may take time to process
- Progress is shown in the "Processing Result" box
- Analysis results are stored permanently in Parquet files
- OAuth tokens are cached in `.credentials/` directory

