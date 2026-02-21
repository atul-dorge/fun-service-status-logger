"""Web logger for displaying status updates via web interface."""
from flask import Flask, jsonify, render_template_string
from datetime import datetime
from typing import List, Dict, Any
from collections import deque
import threading
import logging
import os

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Status Logger - Service Updates</title>
    <meta http-equiv="refresh" content="30">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
            padding: 20px;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        h1 {
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 2em;
        }
        .stats {
            display: flex;
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            flex: 1;
        }
        .stat-card h3 {
            color: #7f8c8d;
            font-size: 0.9em;
            margin-bottom: 10px;
        }
        .stat-card .value {
            font-size: 2em;
            font-weight: bold;
            color: #2c3e50;
        }
        .log-entry {
            background: white;
            margin: 15px 0;
            padding: 20px;
            border-left: 4px solid #3498db;
            border-radius: 4px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            transition: transform 0.2s;
        }
        .log-entry:hover {
            transform: translateX(5px);
        }
        .log-entry.resolved {
            border-left-color: #27ae60;
        }
        .log-entry.investigating {
            border-left-color: #e74c3c;
        }
        .log-entry.monitoring {
            border-left-color: #f39c12;
        }
        .timestamp {
            color: #7f8c8d;
            font-size: 0.85em;
            margin-bottom: 10px;
        }
        .title {
            font-size: 1.2em;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
        }
        .components {
            color: #34495e;
            margin: 8px 0;
        }
        .components strong {
            color: #2c3e50;
        }
        .status {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: bold;
            margin-top: 10px;
        }
        .status.resolved {
            background: #d4edda;
            color: #155724;
        }
        .status.investigating {
            background: #f8d7da;
            color: #721c24;
        }
        .status.monitoring {
            background: #fff3cd;
            color: #856404;
        }
        .no-logs {
            text-align: center;
            padding: 40px;
            color: #7f8c8d;
        }
        .refresh-info {
            text-align: right;
            color: #7f8c8d;
            font-size: 0.85em;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔔 Service Status Updates</h1>
        <div class="refresh-info">Auto-refreshes every 30 seconds</div>
        
        <div class="stats">
            <div class="stat-card">
                <h3>Total Updates</h3>
                <div class="value">{{ logs|length }}</div>
            </div>
            <div class="stat-card">
                <h3>Latest Update</h3>
                <div class="value" style="font-size: 1em;">{{ logs[0].timestamp[:19] if logs else 'N/A' }}</div>
            </div>
        </div>
        
        {% if logs %}
            {% for log in logs %}
            <div class="log-entry {{ log.status.lower() }}">
                <div class="timestamp">📅 {{ log.timestamp }}</div>
                <div class="title">{{ log.title }}</div>
                {% if log.components %}
                <div class="components">
                    <strong>Affected Components:</strong> {{ log.components|join(', ') }}
                </div>
                {% endif %}
                <div>
                    <span class="status {{ log.status.lower() }}">{{ log.status }}</span>
                </div>
            </div>
            {% endfor %}
        {% else %}
            <div class="no-logs">
                <p>No status updates yet. Waiting for new emails...</p>
            </div>
        {% endif %}
    </div>
</body>
</html>
"""


class WebLogger:
    """Logger that provides web interface for viewing status updates."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.port = config.get("port", 8080)
        self.host = config.get("host", "0.0.0.0")
        self.logs = deque(maxlen=1000)  # Keep last 1000 logs
        self.app = Flask(__name__)
        self._setup_routes()
        self.thread = None
    
    def _setup_routes(self):
        """Setup Flask routes."""
        @self.app.route('/')
        def index():
            return render_template_string(HTML_TEMPLATE, logs=list(self.logs))
        
        @self.app.route('/api/logs')
        def api_logs():
            return jsonify(list(self.logs))
        
        @self.app.route('/api/logs/latest')
        def api_latest():
            return jsonify(list(self.logs)[:10])  # Latest 10
    
    def log(self, extracted_data: Dict[str, Any], components: List[str], status: str):
        """Log status update to web interface."""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "published": extracted_data.get("published", ""),
            "title": extracted_data.get("title", "Unknown"),
            "components": components,
            "status": status or "Unknown",
            "description": extracted_data.get("description", "")[:500]  # Truncate
        }
        self.logs.appendleft(log_entry)
    
    def start(self):
        """Start web server in background thread."""
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        logging.getLogger(__name__).info(f"Web logger started at http://{self.host}:{self.port}")
    
    def _run(self):
        """Run Flask app."""
        port = int(os.environ.get("PORT", self.port))
        self.app.run(host=self.host, port=port, debug=False, use_reloader=False)
