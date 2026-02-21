"""JSON parser for extracting structured data from email bodies."""
import json
import logging
import re
from typing import Dict, Any, Optional
from jsonpath_ng import parse as jsonpath_parse

logger = logging.getLogger(__name__)


class JSONParser:
    """Parser for extracting JSON from email bodies and extracting fields."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.json_path = config.get("json_path", "$")
    
    def parse(self, email_body: str) -> Optional[Dict[str, Any]]:
        """Extract JSON from email body and navigate to specified path."""
        # Extract JSON from email body (handle multiline JSON)
        json_match = re.search(r'\{.*\}', email_body, re.DOTALL)
        if not json_match:
            return None
        
        try:
            json_str = json_match.group(0)
            # Escape literal control characters inside JSON string values
            # (e.g. actual newlines in description fields from email bodies)
            json_str = re.sub(r'(?<=[^\\])\n', r'\\n', json_str)
            json_str = re.sub(r'(?<=[^\\])\r', r'\\r', json_str)
            data = json.loads(json_str)
            
            # Navigate to the specified path if not root
            if self.json_path != "$":
                jsonpath_expr = jsonpath_parse(self.json_path)
                matches = [match.value for match in jsonpath_expr.find(data)]
                
                if matches:
                    return matches[0]
                return None
            
            return data
        except json.JSONDecodeError as e:
            logger.debug(f"Error parsing JSON: {e}")
            return None
        except Exception as e:
            logger.debug(f"Error extracting JSON path: {e}")
            return None
    
    def extract_fields(self, parsed_data: Dict[str, Any], field_config: Dict[str, str]) -> Dict[str, Any]:
        """Extract specific fields from parsed data using JSONPath."""
        extracted = {}
        
        for field_name, json_path in field_config.items():
            try:
                jsonpath_expr = jsonpath_parse(json_path)
                matches = [match.value for match in jsonpath_expr.find(parsed_data)]
                extracted[field_name] = matches[0] if matches else None
            except Exception as e:
                logger.debug(f"Error extracting field {field_name}: {e}")
                extracted[field_name] = None
        
        return extracted
