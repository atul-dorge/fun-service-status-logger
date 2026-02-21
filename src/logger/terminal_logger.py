"""Terminal logger for printing status updates to console."""
from datetime import datetime
from typing import Dict, Any, List


class TerminalLogger:
    """Logger that outputs to terminal."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.format_template = config.get("output_format", 
            "[{published}] Product: {extracted_components} - Status: {extracted_status}")
    
    def log(self, extracted_data: Dict[str, Any], components: List[str], status: str):
        """Log status update to terminal."""
        # Format timestamp
        published = extracted_data.get("published", "")
        formatted_time = self._format_timestamp(published)
        
        # Format components
        components_str = ", ".join(components) if components else "Unknown"
        
        # Format output
        output = self.format_template.format(
            published=formatted_time,
            extracted_components=components_str,
            extracted_status=status or "Unknown"
            # **extracted_data
        )
        
        print(output)
    
    def _format_timestamp(self, timestamp_str: str) -> str:
        """Format timestamp string to readable format."""
        if not timestamp_str:
            return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Try common formats
        formats = [
            "%a, %d %b %Y %H:%M:%S %Z",
            "%a, %d %b %Y %H:%M:%S %z",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S"
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(timestamp_str, fmt)
                return dt.strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
        
        # If parsing fails, return original
        return timestamp_str
