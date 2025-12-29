from selenium import webdriver
from selenium.webdriver.support.select import Select
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import logging
import sys
from pathlib import Path
import configparser

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not installed. Install with: pip install python-dotenv")
    print("Using system environment variables only.")

# Configuration
class Config:
    def __init__(self):
        self.selenium_url = os.environ.get("SELENIUM_URL", "http://selenium:4444/wd/hub")
        self.username = os.environ.get("UDEC_USERNAME")
        self.password = os.environ.get("UDEC_PASSWORD")
        self.headless = os.environ.get("HEADLESS", "true").lower() == "true"
        self.wait_timeout = int(os.environ.get("WAIT_TIMEOUT", "10"))
        self.log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
        
        # Load config.ini
        self.config_parser = configparser.ConfigParser()
        config_file = Path("config.ini")
        if not config_file.exists():
            raise RuntimeError(
                "config.ini file not found. Please create it from config.ini.example:\n"
                "  cp config.ini.example config.ini\n"
                "Then edit config.ini with your actual values."
            )
        self.config_parser.read(config_file)
        
        # Read automation config
        self.title = self.config_parser.get('automation', 'title')
        self.category = self.config_parser.get('automation', 'category')
        self.phone = self.config_parser.get('automation', 'phone')
        self.location = self.config_parser.get('automation', 'location')
        self.description = self.config_parser.get('automation', 'description')
        
        # Read URLs
        self.login_url = self.config_parser.get('urls', 'login_url')
        self.create_ad_url = self.config_parser.get('urls', 'create_ad_url')
        
    def validate(self):
        """Validate required configuration"""
        missing = []
        if not self.username:
            missing.append("UDEC_USERNAME")
        if not self.password:
            missing.append("UDEC_PASSWORD")
        
        if missing:
            raise RuntimeError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                f"Please set these variables or create a .env file based on .env.example"
            )
        
        # Validate config.ini values
        config_missing = []
        if self.title == "Your ad title here":
            config_missing.append("title")
        if self.phone == "+1234567890":
            config_missing.append("phone")
        if self.description == "Your ad description here. Include details about your service or product.":
            config_missing.append("description")
        if "YOUR_USER_ID" in self.create_ad_url:
            config_missing.append("user ID in create_ad_url")
            
        if config_missing:
            raise RuntimeError(
                f"config.ini contains placeholder values. Please edit config.ini and update: {', '.join(config_missing)}"
            )

def setup_logging(level):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, level),
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('automation.log')
        ]
    )
    return logging.getLogger(__name__)

def create_webdriver(config):
    """Create and configure webdriver"""
    logger = logging.getLogger(__name__)
    logger.info(f"Connecting to Selenium at: {config.selenium_url}")
    
    options = Options()
    if config.headless:
        options.add_argument("--headless")
        logger.info("Running in headless mode")
    
    # Additional Chrome options for better stability
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    
    try:
        br = webdriver.Remote(command_executor=config.selenium_url, options=options)
        logger.info("Successfully connected to Selenium")
        return br
    except Exception as e:
        logger.error(f"Failed to connect to Selenium: {e}")
        logger.error("Make sure Selenium server is running. Try: docker compose up -d selenium")
        raise

def main():
    # Initialize configuration
    config = Config()
    logger = setup_logging(config.log_level)
    
    try:
        config.validate()
        logger.info("Starting automads automation")
        
        # Create webdriver
        br = create_webdriver(config)
        wait = WebDriverWait(br, config.wait_timeout)
        
        try:
            # Login process
            logger.info("Navigating to login page")
            br.get(config.login_url)
            
            logger.info("Filling login credentials")
            user = wait.until(EC.presence_of_element_located((By.ID, 'edit-name')))
            user.send_keys(config.username)
            password = wait.until(EC.presence_of_element_located((By.ID, 'edit-pass')))
            password.send_keys(config.password)
            password.submit()
            
            logger.info("Waiting for login to complete")
            wait.until(EC.url_changes(config.login_url))
            logger.info("Login successful")

            # Navigate to classified ad creation
            logger.info("Navigating to classified ad creation page")
            br.get(config.create_ad_url)
            
            # Fill out the form
            logger.info("Filling out classified ad form")
            title = wait.until(EC.presence_of_element_located((By.ID, 'edit-title')))
            title.send_keys(config.title)
            
            taxonomy = wait.until(EC.presence_of_element_located((By.ID, 'edit-taxonomy-1')))
            tax_sel = Select(taxonomy)
            tax_sel.select_by_visible_text(config.category)
            
            body = wait.until(EC.presence_of_element_located((By.ID, 'edit-body')))
            body.send_keys(config.description)
            
            telefono = wait.until(
                EC.presence_of_element_located((By.ID, 'edit-field-telefono-0-value'))
            )
            telefono.send_keys(config.phone)
            
            sede = Select(
                wait.until(EC.presence_of_element_located((By.ID, 'edit-field-sede-value')))
            )
            sede.select_by_visible_text(config.location)
            
            logger.info("Submitting classified ad")
            title.submit()
            
            logger.info("Automation completed successfully")
            if logger.level <= logging.DEBUG:
                print(br.page_source)
                
        finally:
            br.quit()
            logger.info("Browser closed")
            
    except Exception as e:
        logger.error(f"Automation failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

