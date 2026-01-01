# Personal Library Scanner

Built because manual data entry for keeping track of books sucks.

## What it does
- Scans books with your camera using Claude's vision API
- Fetches proper metadata from Google Books
- Exports to multiple formats (LibraryThing, Goodreads, Notion, JSON, Markdown)
- Saves and loads scanning sessions
- No more typing ISBNs like it's 1999

## Features
- **Camera scanning** - Point and click to detect books from photos
- **Manual entry** - Traditional input when camera isn't available
- **Smart metadata** - Automatic lookup via Google Books API
- **Multi-format export** - LibraryThing, Goodreads, Notion, JSON, Markdown
- **Session persistence** - Save your work and resume later
- **Easy deployment** - Docker support included

## Quick Start (Docker - Recommended)

1. **Clone and configure**
   ```bash
   git clone <your-repo-url>
   cd personal-library-scanner
   cp .env.example .env
   ```

2. **Add your API key to `.env`**
   ```bash
   ANTHROPIC_API_KEY=your_actual_api_key_here
   ```

3. **Run with Docker Compose**
   ```bash
   docker-compose up
   ```

4. **Open your browser**
   ```
   http://localhost:8501
   ```

That's it. You're running.

## Manual Setup (Without Docker)

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd personal-library-scanner
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

5. **Run the application**
   ```bash
   streamlit run src/personal_library/app.py
   ```

## Getting API Keys

### Anthropic API Key (Required)
1. Sign up at [https://console.anthropic.com](https://console.anthropic.com)
2. Navigate to API Keys section
3. Create a new key
4. Add to `.env` file as `ANTHROPIC_API_KEY`

### Google Books API (Optional)
The app works without a Google Books API key for basic usage. If you need higher rate limits:
1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Enable the Books API
3. Create credentials
4. Add to `.env` file as `GOOGLE_BOOKS_API_KEY`

## How to Use

### Camera Capture Mode
1. Select "Camera Capture" mode
2. Take a photo of your bookshelf
3. Click "Detect Books"
4. Review detected books
5. Add to processing queue
6. Verify metadata matches
7. Export in your preferred format

### Manual Entry Mode
1. Select "Manual Entry" mode
2. Enter book title and author
3. Click "Add Book"
4. Select the correct book from search results
5. Process selections
6. Export in your preferred format

### Session Management
- **Save Session**: Click "💾 Save Session" in the sidebar to save your current work
- **Load Session**: Browse recent sessions in the sidebar and click "Load"
- **Auto-naming**: Sessions are automatically timestamped if you don't provide a name
- Sessions are stored in `data/sessions/` as JSON files

### Export Formats
Once you've processed books, export to any of these formats:
- **LibraryThing CSV** - Direct import to LibraryThing
- **Goodreads CSV** - Import to Goodreads library
- **Notion CSV** - Import to Notion databases
- **JSON** - Structured data with full metadata
- **Markdown** - Beautiful reading list for documentation

## Deployment Options

### Local Development
```bash
streamlit run src/personal_library/app.py
```

### Docker
```bash
docker build -t personal-library-scanner .
docker run -p 8501:8501 --env-file .env personal-library-scanner
```

### Docker Compose (Recommended)
```bash
docker-compose up -d
```

### Streamlit Cloud
1. Fork this repository
2. Connect to [Streamlit Cloud](https://streamlit.io/cloud)
3. Add `ANTHROPIC_API_KEY` to Streamlit secrets
4. Deploy

## Cost Considerations

- **Anthropic API**: ~$0.25 per 1000 book scans (using Claude Haiku)
- **Google Books API**: Free for standard usage (no key required)
- Scanning a typical bookshelf (20-30 books) costs less than $0.01

## Privacy & Security

- API keys stored in `.env` (never committed to git)
- Camera images processed in-memory only
- No data stored on external servers
- All processing happens in your environment

## Project Structure

```
personal-library-scanner/
├── src/personal_library/
│   ├── app.py              # Main Streamlit application
│   ├── book_detection.py   # Claude vision integration
│   ├── book_metadata.py    # Google Books API client
│   ├── camera.py           # Camera input handling
│   ├── config.py           # Configuration management
│   ├── session_manager.py  # Save/load session functionality
│   └── exporters.py        # Multi-format export system
├── data/sessions/          # Saved scanning sessions
├── Dockerfile              # Container definition
├── docker-compose.yml      # Easy deployment config
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
└── README.md              # You are here
```

## Troubleshooting

**"No module named streamlit"**
- Run `pip install -r requirements.txt`

**"API key not found"**
- Ensure `.env` file exists with `ANTHROPIC_API_KEY` set
- For Docker, restart containers after updating `.env`

**"Camera not working"**
- Ensure HTTPS connection (required for browser camera access)
- Grant camera permissions in browser
- Try manual entry mode instead

**"Books not detected correctly"**
- Ensure good lighting in photos
- Capture book spines clearly
- Try photographing fewer books per image

## Contributing

This is a personal project, but suggestions welcome. Open an issue or PR.

## License

MIT License - see LICENSE file

## Why?

Because life's too short to manually catalog your library. This tool does the heavy lifting so you can spend more time reading and less time data-entering.

Built with Streamlit, Claude API, and a healthy dislike for repetitive tasks.
