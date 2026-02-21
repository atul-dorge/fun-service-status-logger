"""Main entry point for the status logger."""
import time
import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config_loader import ConfigLoader
from gmail_client_module.gmail_client import GmailClient
from parser.json_parser import JSONParser
from extractor.component_parser import ComponentExtractor
from logger.terminal_logger import TerminalLogger
from logger.web_logger import WebLogger

logger = logging.getLogger(__name__)


class StatusLogger:
    """Main orchestrator for status logging system."""
    
    def __init__(self, config_path: str = "config/services.json"):
        self.config = ConfigLoader(config_path)
        self.gmail_client = self._initialize_gmail_client()
        self.loggers = self._initialize_loggers()
    
    def _initialize_gmail_client(self) -> GmailClient:
        """Initialize Gmail client from configuration."""
        gmail_config = self.config.get_gmail_config()
        return GmailClient(
            credentials_file=gmail_config.get("credentials_file", "credentials.json"),
            token_file=gmail_config.get("token_file", "token.json"),
            scopes=gmail_config.get("scopes", ["https://www.googleapis.com/auth/gmail.readonly"])
        )
    
    def _initialize_loggers(self):
        """Initialize all configured loggers."""
        loggers = []
        
        for output_config in self.config.get_outputs():
            if not output_config.get("enabled"):
                continue
            
            output_type = output_config.get("type")
            
            if output_type == "terminal":
                output = TerminalLogger(output_config)
                loggers.append(output)
            elif output_type == "web":
                web_logger = WebLogger(output_config)
                web_logger.start()
                loggers.append(web_logger)
        
        return loggers
    
    def process_service(self, service_config: dict):
        """Process emails for a specific service configuration."""
        label = service_config.get("label")
        service_name = service_config.get("service_name", "Unknown")
        
        if not label:
            logger.warning(f"No label configured for service {service_name}")
            return

        logger.debug(f"Checking emails for service '{service_name}' (label: {label})...")
        emails = self.gmail_client.get_unread_emails_by_label(label)

        if not emails:
            logger.debug(f"No unread emails found for label '{label}'")
            return

        logger.debug(f"Found {len(emails)} unread email(s)")
        
        # Initialize parser and extractor
        parser_config = service_config.get("parser", {})
        parser = JSONParser(parser_config)
        
        component_config = service_config.get("component_extraction", {})
        extractor = ComponentExtractor(component_config)
        
        # Process each email
        for email in emails:
            try:
                # Parse JSON from email body
                logger.debug(f"Email body: {email['body']}")
                parsed = parser.parse(email["body"])
                if not parsed:
                    logger.warning(f"Could not parse JSON from email: {email['subject']}")
                    continue
                
                # Extract fields
                fields_config = service_config.get("fields", {})
                extracted = parser.extract_fields(parsed, fields_config)
                
                # Extract components and status
                description = extracted.get("description", "")
                components = extractor.extract_components(description)
                status = extractor.extract_status(description)
                
                # Log to all outputs
                for output in self.loggers:
                    output.log(extracted, components, status)
                
                # Mark email as read
                self.gmail_client.mark_as_read(email["id"])
                logger.debug(f"Processed and marked as read: {email['subject']}")

            except Exception as e:
                logger.exception(f"Error processing email {email.get('id', 'unknown')}: {e}")
    
    def run(self):
        """Main loop for polling and processing emails."""
        logger.info("=" * 60)
        logger.info("Status Logger Started")
        logger.info("=" * 60)
        logger.info(f"Polling interval: {self.config.get_polling_interval()} seconds")
        logger.info(f"Monitoring {len(self.config.get_services())} service(s)")
        logger.info("=" * 60)
        
        try:
            while True:
                try:
                    # Process each configured service
                    for service_config in self.config.get_services():
                        self.process_service(service_config)
                    
                    # Wait before next poll
                    time.sleep(self.config.get_polling_interval())
                    
                except KeyboardInterrupt:
                    logger.info("Shutting down...")
                    break
                except Exception as e:
                    logger.exception(f"Error in main loop: {e}")
                    time.sleep(self.config.get_polling_interval())

        except Exception as e:
            logger.critical(f"Fatal error: {e}", exc_info=True)


def main():
    """Entry point."""
    import argparse

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-8s %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    parser = argparse.ArgumentParser(description="Email-based Status Logger")
    parser.add_argument(
        "--config",
        type=str,
        default="config/services.json",
        help="Path to configuration file"
    )

    args = parser.parse_args()

    try:
        status_logger = StatusLogger(config_path=args.config)
        status_logger.run()
    except FileNotFoundError as e:
        logger.error(f"Configuration error: {e}")
        logger.error("Please ensure config/services.json exists and is properly configured.")
        sys.exit(1)
    except Exception as e:
        logger.exception(f"Failed to start logger: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
