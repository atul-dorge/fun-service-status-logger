"""Extract components and status from description text."""
import logging
import re
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class ComponentExtractor:
    """Extracts affected components and status from description text."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.enabled = config.get("enabled", False)
        self.component_pattern = config.get("pattern", "")
        self.status_pattern = config.get("status_pattern", "")
    
    def extract_components(self, description: str) -> List[str]:
        """Extract list of affected components from description."""
        if not self.enabled or not description:
            return []
        
        components = []
        
        try:
            match = re.search(self.component_pattern, description, re.MULTILINE)
            if match:
                component_text = match.group(1)
                # Extract component names (remove status in parentheses)
                component_lines = component_text.strip().split('\n')
                for line in component_lines:
                    line = re.sub(r'^[-•]\s*', '', line)  # strip optional bullet/dash
                    name = re.sub(r'\s*\([^)]+\)\s*$', '', line).strip()  # strip (Status)
                    if name:
                        components.append(name)
        except Exception as e:
            logger.debug(f"Error extracting components: {e}")
        
        return components
    
    def extract_status(self, description: str) -> Optional[str]:
        """Extract status (e.g., Resolved, Investigating) from description."""
        if not self.enabled or not description:
            return None
        
        try:
            match = re.search(self.status_pattern, description, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        except Exception as e:
            logger.debug(f"Error extracting status: {e}")
        
        return None
