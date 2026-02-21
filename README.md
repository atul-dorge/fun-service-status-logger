# Email-Based Status Logger

A configurable, extensible system for monitoring service status updates via Gmail. Automatically checks for unread emails with specific labels, parses JSON data, extracts status information, and logs updates to terminal and web interface.

## Features

- ✅ **Configuration-driven**: Add new services with just JSON configuration
- ✅ **Multiple outputs**: Terminal logging and web interface
- ✅ **Gmail integration**: Automatically fetches and processes unread emails
- ✅ **Flexible parsing**: JSONPath-based field extraction
- ✅ **Component extraction**: Automatically extracts affected components and status
- ✅ **Web dashboard**: Beautiful web interface for viewing logs
- ✅ **Extensible**: Easy to add new parsers, extractors, or loggers

## Architecture

```
fun-service-status-logger/
├── config/
│   └── services.json          # Service configurations
├── src/
│   ├── gmail_client_module/
│   │   └── gmail_client.py   # Gmail API wrapper
│   ├── parser/
│   │   └── json_parser.py     # JSON body parser
│   ├── extractor/
│   │   └── component_parser.py # Component/status extractor
│   ├── logger/
│   │   ├── terminal_logger.py # Terminal output
│   │   └── web_logger.py      # Web interface
│   ├── config_loader.py       # Configuration management
│   └── main.py                # Entry point
├── requirements.txt
└── README.md
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Gmail API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Gmail API
4. Create OAuth 2.0 credentials:
   - Go to "Credentials" → "Create Credentials" → "OAuth client ID"
   - Choose "Desktop app"
   - Download the credentials JSON file
5. Save the credentials file as `credentials.json` in the project root

### 3. Configure Services

Edit `config/services.json` to match your email setup:

```json
{
  "gmail": {
    "credentials_file": "credentials.json",
    "token_file": "token.json",
    "scopes": ["https://www.googleapis.com/auth/gmail.readonly"]
  },
  "polling_interval_seconds": 60,
  "services": [
    {
      "id": "openai-errors",
      "label": "openai-errors",
      "service_name": "OpenAI",
      "parser": {
        "type": "json",
        "json_path": "$.status_update"
      },
      "fields": {
        "title": "$.title",
        "description": "$.description",
        "published": "$.published",
        "source": "$.source"
      },
      "component_extraction": {
        "enabled": true,
        "pattern": "Affected components\\s*\\n((?:[-•]\\s*[^\\n]+\\n?)+)",
        "status_pattern": "Status:\\s*([^\\n]+)"
      }
    }
  ],
  "outputs": [
    {
      "type": "terminal",
      "enabled": true
    },
    {
      "type": "web",
      "enabled": true,
      "port": 8080,
      "host": "0.0.0.0"
    }
  ]
}
```

### 4. Run the Logger

```bash
python src/main.py
```

On first run, you'll be prompted to authenticate with Gmail. A browser window will open for OAuth authentication.

## Usage

### Basic Usage

```bash
python src/main.py
```

### Custom Config File

```bash
python src/main.py --config path/to/custom/config.json
```

### Access Web Interface

Once running, visit:
- **Local**: http://localhost:8080
- **Network**: http://YOUR_IP:8080 (if host is 0.0.0.0)

## Adding a New Service

To add a new service, simply add a new entry to `config/services.json`:

```json
{
  "id": "another-service",
  "label": "another-label",
  "service_name": "Another Service",
  "parser": {
    "type": "json",
    "json_path": "$.status_update"
  },
  "fields": {
    "title": "$.title",
    "description": "$.description",
    "published": "$.published"
  },
  "component_extraction": {
    "enabled": true,
    "pattern": "Your pattern here",
    "status_pattern": "Status:\\s*([^\\n]+)"
  }
}
```

No code changes required!

## Configuration Reference

### Service Configuration

- `id`: Unique identifier for the service
- `label`: Gmail label name to monitor
- `service_name`: Display name for the service
- `parser.type`: Parser type (currently "json")
- `parser.json_path`: JSONPath to navigate to the data object
- `fields`: JSONPath mappings for field extraction
- `component_extraction.enabled`: Enable component/status extraction
- `component_extraction.pattern`: Regex pattern for components
- `component_extraction.status_pattern`: Regex pattern for status

### Output Configuration

- `type`: Output type ("terminal" or "web")
- `enabled`: Enable/disable this output
- `port`: Web server port (web only)
- `host`: Web server host (web only)

## Deployment

### Local Deployment

The web interface runs on `0.0.0.0:8080` by default, making it accessible on your local network.

### Cloud Deployment

#### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "src/main.py"]
```

#### Using Cloud Run / Heroku

1. Set environment variables for configuration
2. Deploy with `gunicorn` or similar WSGI server
3. Expose port 8080

### Using ngrok (Quick External Access)

```bash
ngrok http 8080
```

This gives you a public URL to access the web interface.

## Example Output

### Terminal Output

```
[2025-11-25 21:14:16] Product: Conversations, Compliance API, Login - Status: Resolved
```

### Web Interface

The web interface displays:
- Total number of updates
- Latest update timestamp
- List of all status updates with:
  - Timestamp
  - Title
  - Affected components
  - Status badge

## Troubleshooting

### Gmail Authentication Issues

- Ensure `credentials.json` is in the project root
- Check that Gmail API is enabled in Google Cloud Console
- Delete `token.json` and re-authenticate if needed

### No Emails Found

- Verify the label name matches exactly (case-sensitive)
- Ensure emails are unread
- Check that the label exists in Gmail

### JSON Parsing Errors

- Verify the JSON structure matches your configuration
- Check `json_path` configuration matches your data structure
- Review email body format

## License

MIT
