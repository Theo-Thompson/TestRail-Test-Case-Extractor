"""Configuration management for TestRail extractor."""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    """Manages persistent configuration for the TestRail extractor."""
    
    CONFIG_FILE = "config.json"
    DEFAULT_CONFIG = {
        "output_path": "./output",
        "default_formats": ["json", "csv"],
        "timestamp_filenames": True
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration manager.
        
        Args:
            config_path: Optional path to config file. Defaults to config.json in current directory.
        """
        if config_path:
            self.config_path = Path(config_path)
        else:
            self.config_path = Path(self.CONFIG_FILE)
        
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default if not exists.
        
        Returns:
            Configuration dictionary
        """
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    # Merge with defaults for any missing keys
                    return {**self.DEFAULT_CONFIG, **config}
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load config file: {e}")
                print("Using default configuration.")
                return self.DEFAULT_CONFIG.copy()
        else:
            # Create default config file
            self._save_config(self.DEFAULT_CONFIG)
            return self.DEFAULT_CONFIG.copy()
    
    def _save_config(self, config: Dict[str, Any]) -> None:
        """Save configuration to file.
        
        Args:
            config: Configuration dictionary to save
        """
        try:
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
        except IOError as e:
            print(f"Warning: Could not save config file: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value.
        
        Args:
            key: Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set a configuration value and save to file.
        
        Args:
            key: Configuration key
            value: Value to set
        """
        self.config[key] = value
        self._save_config(self.config)
    
    def update(self, updates: Dict[str, Any]) -> None:
        """Update multiple configuration values at once.
        
        Args:
            updates: Dictionary of key-value pairs to update
        """
        self.config.update(updates)
        self._save_config(self.config)
    
    @property
    def output_path(self) -> str:
        """Get the configured output path."""
        return self.config.get("output_path", self.DEFAULT_CONFIG["output_path"])
    
    @output_path.setter
    def output_path(self, path: str) -> None:
        """Set the output path."""
        self.set("output_path", path)
    
    @property
    def default_formats(self) -> list:
        """Get the default export formats."""
        return self.config.get("default_formats", self.DEFAULT_CONFIG["default_formats"])
    
    @property
    def timestamp_filenames(self) -> bool:
        """Get whether to add timestamps to filenames."""
        return self.config.get("timestamp_filenames", self.DEFAULT_CONFIG["timestamp_filenames"])

