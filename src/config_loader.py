"""Configuration loader for the status logger."""
import json
from typing import Dict, List, Any
from pathlib import Path


class ConfigLoader:
    """Loads and provides access to configuration."""
    
    def __init__(self, config_path: str = "config/services.json"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(self.config_path) as f:
            return json.load(f)
    
    def get_gmail_config(self) -> Dict[str, Any]:
        """Get Gmail API configuration."""
        return self.config.get("gmail", {})
    
    def get_services(self) -> List[Dict[str, Any]]:
        """Get list of service configurations."""
        return self.config.get("services", [])
    
    def get_polling_interval(self) -> int:
        """Get polling interval in seconds."""
        return self.config.get("polling_interval_seconds", 60)
    
    def get_outputs(self) -> List[Dict[str, Any]]:
        """Get list of output configurations."""
        return self.config.get("outputs", [])
