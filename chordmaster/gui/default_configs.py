"""
Default GUI Configurations
Provides default configurations for common use cases
"""

import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum


class ConfigPreset(Enum):
    """Configuration presets"""
    MINIMAL = "minimal"
    BASIC = "basic"
    STANDARD = "standard"
    ADVANCED = "advanced"
    PROFESSIONAL = "professional"
    DEBUG = "debug"


@dataclass
class DefaultConfiguration:
    """Default configuration for a component or system"""
    name: str
    preset: ConfigPreset
    description: str
    ui_config: Dict[str, Any] = field(default_factory=dict)
    parameters: Dict[str, Any] = field(default_factory=dict)
    layout: Dict[str, Any] = field(default_factory=dict)
    validation: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class DefaultConfigurationManager:
    """Manages default configurations"""

    def __init__(self):
        self.configs: Dict[str, DefaultConfiguration] = {}
        self._load_default_configs()

    def _load_default_configs(self):
        """Load all default configurations"""
        # Minimal preset
        self.configs["minimal"] = DefaultConfiguration(
            name="minimal",
            preset=ConfigPreset.MINIMAL,
            description="Minimal configuration with only essential components",
            ui_config=self._get_minimal_ui_config(),
            parameters=self._get_minimal_parameters(),
            layout=self._get_minimal_layout()
        )

        # Basic preset
        self.configs["basic"] = DefaultConfiguration(
            name="basic",
            preset=ConfigPreset.BASIC,
            description="Basic configuration for simple use cases",
            ui_config=self._get_basic_ui_config(),
            parameters=self._get_basic_parameters(),
            layout=self._get_basic_layout()
        )

        # Standard preset
        self.configs["standard"] = DefaultConfiguration(
            name="standard",
            preset=ConfigPreset.STANDARD,
            description="Standard configuration for typical usage",
            ui_config=self._get_standard_ui_config(),
            parameters=self._get_standard_parameters(),
            layout=self._get_standard_layout()
        )

        # Advanced preset
        self.configs["advanced"] = DefaultConfiguration(
            name="advanced",
            preset=ConfigPreset.ADVANCED,
            description="Advanced configuration with additional features",
            ui_config=self._get_advanced_ui_config(),
            parameters=self._get_advanced_parameters(),
            layout=self._get_advanced_layout()
        )

        # Professional preset
        self.configs["professional"] = DefaultConfiguration(
            name="professional",
            preset=ConfigPreset.PROFESSIONAL,
            description="Professional configuration with all features",
            ui_config=self._get_professional_ui_config(),
            parameters=self._get_professional_parameters(),
            layout=self._get_professional_layout()
        )

        # Debug preset
        self.configs["debug"] = DefaultConfiguration(
            name="debug",
            preset=ConfigPreset.DEBUG,
            description="Debug configuration with development tools",
            ui_config=self._get_debug_ui_config(),
            parameters=self._get_debug_parameters(),
            layout=self._get_debug_layout()
        )

    def get_config(self, preset: ConfigPreset) -> DefaultConfiguration:
        """Get configuration for a preset"""
        config_name = preset.value
        if config_name not in self.configs:
            raise ValueError(f"Configuration preset {preset} not found")
        return self.configs[config_name]

    def get_config_by_name(self, name: str) -> DefaultConfiguration:
        """Get configuration by name"""
        if name not in self.configs:
            raise ValueError(f"Configuration {name} not found")
        return self.configs[name]

    def list_configs(self) -> List[str]:
        """List all available configurations"""
        return list(self.configs.keys())

    def export_config(self, preset: ConfigPreset, format: str = "json") -> str:
        """Export configuration to string"""
        config = self.get_config(preset)
        config_dict = {
            "name": config.name,
            "preset": config.preset.value,
            "description": config.description,
            "ui_config": config.ui_config,
            "parameters": config.parameters,
            "layout": config.layout,
            "validation": config.validation,
            "metadata": config.metadata
        }

        if format == "json":
            return json.dumps(config_dict, indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def _get_minimal_ui_config(self) -> Dict[str, Any]:
        """Get minimal UI configuration"""
        return {
            "components": {
                "parameter_controls": {
                    "type": "accordion_group",
                    "categories": [
                        {
                            "name": "basic",
                            "label": "Basic Parameters",
                            "controls": ["length", "complexity", "key", "mode"]
                        }
                    ]
                },
                "generate_button": {
                    "type": "button",
                    "label": "Generate",
                    "action": "generate"
                }
            },
            "layouts": {
                "main": {
                    "type": "vertical",
                    "sections": ["parameter_controls", "generate_button"]
                }
            }
        }

    def _get_minimal_parameters(self) -> Dict[str, Any]:
        """Get minimal parameters"""
        return {
            "length": {
                "type": "number",
                "label": "Length",
                "default": 8,
                "validation": {
                    "required": True,
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 32
                }
            },
            "complexity": {
                "type": "number",
                "label": "Complexity",
                "default": 3,
                "validation": {
                    "required": True,
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5
                }
            },
            "key": {
                "type": "select",
                "label": "Key",
                "default": "C",
                "validation": {
                    "required": True,
                    "enum": ["C", "D", "E", "F", "G", "A", "B"]
                }
            },
            "mode": {
                "type": "select",
                "label": "Mode",
                "default": "major",
                "validation": {
                    "required": True,
                    "enum": ["major", "minor"]
                }
            }
        }

    def _get_minimal_layout(self) -> Dict[str, Any]:
        """Get minimal layout"""
        return {
            "type": "vertical",
            "spacing": 16,
            "padding": 16,
            "width": "100%"
        }

    def _get_basic_ui_config(self) -> Dict[str, Any]:
        """Get basic UI configuration"""
        return {
            "components": {
                "file_upload": {
                    "type": "file_upload",
                    "accepted_types": [".mid", ".midi"],
                    "max_files": 5
                },
                "parameter_controls": {
                    "type": "accordion_group",
                    "categories": [
                        {
                            "name": "generation",
                            "label": "Generation",
                            "controls": ["length", "complexity", "key", "mode", "tempo"]
                        },
                        {
                            "name": "harmony",
                            "label": "Harmony",
                            "controls": ["enable_extensions"]
                        }
                    ]
                },
                "controls": {
                    "type": "button_group",
                    "buttons": [
                        {"name": "generate", "label": "Generate", "action": "generate"},
                        {"name": "export", "label": "Export", "action": "export"}
                    ]
                }
            }
        }

    def _get_basic_parameters(self) -> Dict[str, Any]:
        """Get basic parameters"""
        return {
            **self._get_minimal_parameters(),
            "tempo": {
                "type": "number",
                "label": "Tempo (BPM)",
                "default": 120,
                "validation": {
                    "required": False,
                    "type": "integer",
                    "minimum": 60,
                    "maximum": 200
                }
            },
            "enable_extensions": {
                "type": "boolean",
                "label": "Enable Extensions",
                "default": False,
                "validation": {
                    "required": False,
                    "type": "boolean"
                }
            }
        }

    def _get_basic_layout(self) -> Dict[str, Any]:
        """Get basic layout"""
        return {
            "type": "sidebar_main",
            "sidebar_width": 300,
            "main_width": "flex",
            "sections": {
                "sidebar": ["file_upload", "parameter_controls"],
                "main": ["controls"]
            }
        }

    def _get_standard_ui_config(self) -> Dict[str, Any]:
        """Get standard UI configuration"""
        return {
            "components": {
                **self._get_basic_ui_config()["components"],
                "similarity_visualization": {
                    "type": "visualization",
                    "visualization_type": "network_graph"
                },
                "results_grid": {
                    "type": "data_grid",
                    "columns": ["filename", "similarity_score", "key", "mode"]
                },
                "filter_panel": {
                    "type": "filter_group",
                    "filters": ["key_filter", "similarity_range"]
                }
            }
        }

    def _get_standard_parameters(self) -> Dict[str, Any]:
        """Get standard parameters"""
        return {
            **self._get_basic_parameters(),
            "randomness": {
                "type": "number",
                "label": "Randomness",
                "default": 0.5,
                "validation": {
                    "required": False,
                    "type": "float",
                    "minimum": 0.0,
                    "maximum": 1.0
                }
            }
        }

    def _get_standard_layout(self) -> Dict[str, Any]:
        """Get standard layout"""
        return {
            **self._get_basic_layout(),
            "sections": {
                "sidebar": ["file_upload", "parameter_controls", "filter_panel"],
                "main": ["similarity_visualization", "results_grid"]
            }
        }

    def _get_advanced_ui_config(self) -> Dict[str, Any]:
        """Get advanced UI configuration"""
        return {
            "components": {
                **self._get_standard_ui_config()["components"],
                "progress_tracker": {
                    "type": "progress",
                    "show_percentage": True,
                    "show_eta": True
                },
                "export_controls": {
                    "type": "button_group",
                    "buttons": [
                        {"name": "export_midi", "label": "Export MIDI"},
                        {"name": "export_csv", "label": "Export CSV"},
                        {"name": "export_json", "label": "Export JSON"}
                    ]
                }
            }
        }

    def _get_advanced_parameters(self) -> Dict[str, Any]:
        """Get advanced parameters"""
        return {
            **self._get_standard_parameters(),
            "time_signature": {
                "type": "select",
                "label": "Time Signature",
                "default": "4/4",
                "validation": {
                    "required": False,
                    "enum": ["4/4", "3/4", "2/4", "6/8", "12/8"]
                }
            },
            "avoid_dissonance": {
                "type": "boolean",
                "label": "Avoid Dissonance",
                "default": True,
                "validation": {
                    "required": False,
                    "type": "boolean"
                }
            }
        }

    def _get_advanced_layout(self) -> Dict[str, Any]:
        """Get advanced layout"""
        return {
            **self._get_standard_layout(),
            "sections": {
                "sidebar": ["file_upload", "parameter_controls", "filter_panel", "export_controls"],
                "main": ["progress_tracker", "similarity_visualization", "results_grid"]
            }
        }

    def _get_professional_ui_config(self) -> Dict[str, Any]:
        """Get professional UI configuration"""
        return {
            "components": {
                **self._get_advanced_ui_config()["components"],
                "batch_processor": {
                    "type": "batch_processor",
                    "max_concurrent": 4
                },
                "midi_processor": {
                    "type": "midi_processor",
                    "auto_analyze": True
                }
            }
        }

    def _get_professional_parameters(self) -> Dict[str, Any]:
        """Get professional parameters"""
        return {
            **self._get_advanced_parameters(),
            "voice_leading_strictness": {
                "type": "number",
                "label": "Voice Leading",
                "default": 0.7,
                "validation": {
                    "required": False,
                    "type": "float",
                    "minimum": 0.0,
                    "maximum": 1.0
                }
            },
            "rhythm_complexity": {
                "type": "number",
                "label": "Rhythm Complexity",
                "default": 2,
                "validation": {
                    "required": False,
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 5
                }
            }
        }

    def _get_professional_layout(self) -> Dict[str, Any]:
        """Get professional layout"""
        return {
            **self._get_advanced_layout(),
            "sections": {
                "sidebar": ["file_upload", "batch_processor", "parameter_controls", "filter_panel", "export_controls"],
                "main": ["midi_processor", "progress_tracker", "similarity_visualization", "results_grid"]
            }
        }

    def _get_debug_ui_config(self) -> Dict[str, Any]:
        """Get debug UI configuration"""
        return {
            "components": {
                **self._get_professional_ui_config()["components"],
                "debug_panel": {
                    "type": "debug_panel",
                    "show_metrics": True,
                    "show_logs": True,
                    "show_performance": True
                }
            }
        }

    def _get_debug_parameters(self) -> Dict[str, Any]:
        """Get debug parameters"""
        return {
            **self._get_professional_parameters(),
            "debug_mode": {
                "type": "boolean",
                "label": "Debug Mode",
                "default": True,
                "validation": {
                    "required": False,
                    "type": "boolean"
                }
            }
        }

    def _get_debug_layout(self) -> Dict[str, Any]:
        """Get debug layout"""
        return {
            **self._get_professional_layout(),
            "sections": {
                "sidebar": ["file_upload", "batch_processor", "parameter_controls", "filter_panel", "export_controls", "debug_panel"],
                "main": ["midi_processor", "progress_tracker", "similarity_visualization", "results_grid"]
            }
        }


def create_default_config(preset: ConfigPreset) -> Dict[str, Any]:
    """Create a default configuration for a preset"""
    manager = DefaultConfigurationManager()
    config = manager.get_config(preset)

    return {
        "ui_config": config.ui_config,
        "parameters": config.parameters,
        "layout": config.layout,
        "validation": config.validation,
        "metadata": {
            **config.metadata,
            "preset": config.preset.value,
            "created_at": json.dumps(None),  # Will be filled by datetime
            "version": "1.0.0"
        }
    }


def get_config_presets() -> List[Dict[str, Any]]:
    """Get list of available configuration presets"""
    manager = DefaultConfigurationManager()

    presets = []
    for preset in ConfigPreset:
        config = manager.get_config(preset)
        presets.append({
            "name": preset.value,
            "label": preset.name.title(),
            "description": config.description,
            "components": len(config.ui_config.get("components", {})),
            "parameters": len(config.parameters)
        })

    return presets


def validate_preset_compatibility(user_config: Dict[str, Any], preset: ConfigPreset) -> List[str]:
    """Validate if user configuration is compatible with a preset"""
    manager = DefaultConfigurationManager()
    default_config = manager.get_config(preset)

    warnings = []

    # Check for missing required parameters
    for param_name, param_config in default_config.parameters.items():
        if param_config.get("required", False) and param_name not in user_config.get("parameters", {}):
            warnings.append(f"Missing required parameter: {param_name}")

    # Check for incompatible parameter types
    for param_name, param_config in default_config.parameters.items():
        if param_name in user_config.get("parameters", {}):
            user_param = user_config["parameters"][param_name]
            default_type = param_config.get("type")
            user_type = user_param.get("type")

            if default_type and user_type and default_type != user_type:
                warnings.append(f"Parameter type mismatch for {param_name}: expected {default_type}, got {user_type}")

    return warnings