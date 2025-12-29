import pytest
import os
from unittest.mock import patch, MagicMock
import sys
import tempfile
from pathlib import Path

# Add the parent directory to the path so we can import main
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import Config, setup_logging, create_webdriver


@pytest.fixture
def temp_config_ini(tmp_path):
    """Create a temporary config.ini file for testing"""
    config_content = """# Configuration file for automads automation
[automation]
title = Test Ad Title
category = Test Category
phone = +1234567891
location = Test Location
description = Test ad description

[selenium]
wait_timeout = 10
page_load_timeout = 30
implicit_wait = 5
chrome_options = --no-sandbox --disable-dev-shm-usage --disable-gpu

[urls]
login_url = http://www.udec.cl/clasificados2/?q=user
create_ad_url = http://www.udec.cl/clasificados2/user/12345?q=node/add/ed-classified
"""
    config_file = tmp_path / "config.ini"
    config_file.write_text(config_content)
    return config_file


class TestConfig:
    """Test the Config class"""
    
    def test_config_defaults(self, temp_config_ini, monkeypatch):
        """Test default configuration values"""
        monkeypatch.chdir(temp_config_ini.parent)
        with patch.dict(os.environ, {}, clear=True):
            config = Config()
            assert config.selenium_url == "http://selenium:4444/wd/hub"
            assert config.headless is True
            assert config.wait_timeout == 10
            assert config.log_level == "INFO"
            assert config.title == "Test Ad Title"
            assert config.phone == "+1234567891"
    
    def test_config_from_env(self, temp_config_ini, monkeypatch):
        """Test configuration from environment variables"""
        monkeypatch.chdir(temp_config_ini.parent)
        env_vars = {
            "SELENIUM_URL": "http://localhost:4444/wd/hub",
            "UDEC_USERNAME": "testuser",
            "UDEC_PASSWORD": "testpass",
            "HEADLESS": "false",
            "WAIT_TIMEOUT": "20",
            "LOG_LEVEL": "DEBUG"
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            config = Config()
            assert config.selenium_url == "http://localhost:4444/wd/hub"
            assert config.username == "testuser"
            assert config.password == "testpass"
            assert config.headless is False
            assert config.wait_timeout == 20
            assert config.log_level == "DEBUG"
    
    def test_config_validation_missing_username(self, temp_config_ini, monkeypatch):
        """Test validation fails when username is missing"""
        monkeypatch.chdir(temp_config_ini.parent)
        with patch.dict(os.environ, {"UDEC_PASSWORD": "testpass"}, clear=True):
            config = Config()
            with pytest.raises(RuntimeError, match="Missing required environment variables: UDEC_USERNAME"):
                config.validate()
    
    def test_config_validation_missing_password(self, temp_config_ini, monkeypatch):
        """Test validation fails when password is missing"""
        monkeypatch.chdir(temp_config_ini.parent)
        with patch.dict(os.environ, {"UDEC_USERNAME": "testuser"}, clear=True):
            config = Config()
            with pytest.raises(RuntimeError, match="Missing required environment variables: UDEC_PASSWORD"):
                config.validate()
    
    def test_config_validation_missing_both(self, temp_config_ini, monkeypatch):
        """Test validation fails when both username and password are missing"""
        monkeypatch.chdir(temp_config_ini.parent)
        with patch.dict(os.environ, {}, clear=True):
            config = Config()
            with pytest.raises(RuntimeError, match="Missing required environment variables: UDEC_USERNAME, UDEC_PASSWORD"):
                config.validate()
    
    def test_config_validation_success(self, temp_config_ini, monkeypatch):
        """Test validation succeeds when all required vars are present"""
        monkeypatch.chdir(temp_config_ini.parent)
        env_vars = {
            "UDEC_USERNAME": "testuser",
            "UDEC_PASSWORD": "testpass"
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            config = Config()
            # Should not raise an exception
            config.validate()
    
    def test_config_missing_file(self, tmp_path, monkeypatch):
        """Test that missing config.ini raises an error"""
        monkeypatch.chdir(tmp_path)
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(RuntimeError, match="config.ini file not found"):
                Config()
    
    def test_config_validation_placeholder_values(self, tmp_path, monkeypatch):
        """Test validation fails when config.ini has placeholder values"""
        monkeypatch.chdir(tmp_path)
        config_content = """[automation]
title = Your ad title here
category = Your category here
phone = +1234567890
location = Your location here
description = Your ad description here. Include details about your service or product.

[selenium]
wait_timeout = 10
page_load_timeout = 30
implicit_wait = 5
chrome_options = --no-sandbox

[urls]
login_url = http://www.udec.cl/clasificados2/?q=user
create_ad_url = http://www.udec.cl/clasificados2/user/YOUR_USER_ID?q=node/add/ed-classified
"""
        config_file = tmp_path / "config.ini"
        config_file.write_text(config_content)
        
        env_vars = {
            "UDEC_USERNAME": "testuser",
            "UDEC_PASSWORD": "testpass"
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            config = Config()
            with pytest.raises(RuntimeError, match="config.ini contains placeholder values"):
                config.validate()


class TestLogging:
    """Test logging setup"""
    
    def test_setup_logging(self):
        """Test logging setup returns a logger"""
        logger = setup_logging("INFO")
        assert logger is not None
        assert logger.name == "main"


class TestWebDriver:
    """Test webdriver creation"""
    
    @patch('main.webdriver.Remote')
    def test_create_webdriver_success(self, mock_remote, temp_config_ini, monkeypatch):
        """Test successful webdriver creation"""
        monkeypatch.chdir(temp_config_ini.parent)
        mock_driver = MagicMock()
        mock_remote.return_value = mock_driver
        
        config = Config()
        config.selenium_url = "http://test:4444/wd/hub"
        config.headless = True
        
        driver = create_webdriver(config)
        
        assert driver == mock_driver
        mock_remote.assert_called_once()
    
    @patch('main.webdriver.Remote')
    def test_create_webdriver_failure(self, mock_remote, temp_config_ini, monkeypatch):
        """Test webdriver creation failure"""
        monkeypatch.chdir(temp_config_ini.parent)
        mock_remote.side_effect = Exception("Connection failed")
        
        config = Config()
        config.selenium_url = "http://test:4444/wd/hub"
        
        with pytest.raises(Exception, match="Connection failed"):
            create_webdriver(config)