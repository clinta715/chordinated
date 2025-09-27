"""
Configuration Schema System

Defines schemas and validation for ChordMaster configuration files.
"""

import json
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from dataclasses import dataclass, asdict, field
import jsonschema

from ..cli.base import ParameterSchema as BaseParameterSchema, ValidationError


@dataclass
class ConfigurationParameter:
    """Extended parameter schema for configuration files."""
    name: str
    type: str  # 'string', 'integer', 'number', 'boolean', 'array', 'object'
    description: str = ""
    required: bool = False
    default: Any = None
    choices: Optional[List[Any]] = None
    minimum: Optional[Union[int, float]] = None
    maximum: Optional[Union[int, float]] = None
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    pattern: Optional[str] = None
    items: Optional['ConfigurationParameter'] = None  # For array items
    properties: Optional[Dict[str, 'ConfigurationParameter']] = None  # For object properties
    additional_properties: bool = False
    validation_rules: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        result = {
            'name': self.name,
            'type': self.type,
            'description': self.description,
            'required': self.required,
        }

        if self.default is not None:
            result['default'] = self.default
        if self.choices is not None:
            result['choices'] = self.choices
        if self.minimum is not None:
            result['minimum'] = self.minimum
        if self.maximum is not None:
            result['maximum'] = self.maximum
        if self.min_length is not None:
            result['min_length'] = self.min_length
        if self.max_length is not None:
            result['max_length'] = self.max_length
        if self.pattern is not None:
            result['pattern'] = self.pattern
        if self.items is not None:
            result['items'] = self.items.to_dict()
        if self.properties is not None:
            result['properties'] = {k: v.to_dict() for k, v in self.properties.items()}
        if self.additional_properties != False:
            result['additional_properties'] = self.additional_properties
        if self.validation_rules is not None:
            result['validation_rules'] = self.validation_rules

        return result


@dataclass
class ToolConfiguration:
    """Configuration for a specific tool."""
    tool_name: str
    version: str
    description: str = ""
    parameters: Dict[str, ConfigurationParameter] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    supported_formats: List[str] = field(default_factory=list)
    category: str = ""

    def __post_init__(self):
        if self.parameters is None:
            self.parameters = {}
        if self.dependencies is None:
            self.dependencies = []
        if self.supported_formats is None:
            self.supported_formats = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'tool_name': self.tool_name,
            'version': self.version,
            'description': self.description,
            'parameters': {k: v.to_dict() for k, v in self.parameters.items()},
            'dependencies': self.dependencies,
            'supported_formats': self.supported_formats,
            'category': self.category
        }

    def get_parameter_schema(self, param_name: str) -> ConfigurationParameter:
        """Get parameter schema by name."""
        if param_name not in self.parameters:
            raise KeyError(f"Parameter '{param_name}' not found in tool '{self.tool_name}'")
        return self.parameters[param_name]

    def validate_parameters(self, parameters: Dict[str, Any]) -> List[str]:
        """Validate parameters against schema. Returns list of validation errors."""
        errors = []

        for param_name, param_schema in self.parameters.items():
            if param_name not in parameters:
                if param_schema.required:
                    errors.append(f"Required parameter '{param_name}' is missing")
                continue

            param_value = parameters[param_name]
            param_errors = self._validate_parameter_value(param_name, param_value, param_schema)
            errors.extend(param_errors)

        return errors

    def _validate_parameter_value(self, name: str, value: Any, schema: ConfigurationParameter) -> List[str]:
        """Validate a single parameter value. Returns list of validation errors."""
        errors = []

        # Type validation
        if not self._validate_type(value, schema.type):
            errors.append(f"Parameter '{name}' must be of type {schema.type}")

        # Choice validation
        if schema.choices and value not in schema.choices:
            errors.append(f"Parameter '{name}' must be one of: {schema.choices}")

        # Numeric range validation
        if schema.type in ['integer', 'number']:
            if schema.minimum is not None and value < schema.minimum:
                errors.append(f"Parameter '{name}' must be >= {schema.minimum}")
            if schema.maximum is not None and value > schema.maximum:
                errors.append(f"Parameter '{name}' must be <= {schema.maximum}")

        # String length validation
        if schema.type == 'string' and isinstance(value, str):
            if schema.min_length is not None and len(value) < schema.min_length:
                errors.append(f"Parameter '{name}' must be at least {schema.min_length} characters long")
            if schema.max_length is not None and len(value) > schema.max_length:
                errors.append(f"Parameter '{name}' must be at most {schema.max_length} characters long")
            if schema.pattern and not __import__('re').match(schema.pattern, value):
                errors.append(f"Parameter '{name}' does not match required pattern: {schema.pattern}")

        # Array validation
        if schema.type == 'array' and isinstance(value, list):
            if schema.items:
                for i, item in enumerate(value):
                    item_errors = self._validate_parameter_value(f"{name}[{i}]", item, schema.items)
                    errors.extend(item_errors)

        # Object validation
        if schema.type == 'object' and isinstance(value, dict):
            if schema.properties:
                for prop_name, prop_schema in schema.properties.items():
                    if prop_name in value:
                        prop_errors = self._validate_parameter_value(f"{name}.{prop_name}", value[prop_name], prop_schema)
                        errors.extend(prop_errors)

        # Custom validation rules
        if schema.validation_rules:
            for rule_name, rule_value in schema.validation_rules.items():
                if rule_name == 'custom_validator':
                    if callable(rule_value):
                        try:
                            if not rule_value(value):
                                errors.append(f"Parameter '{name}' failed custom validation")
                        except Exception as e:
                            errors.append(f"Parameter '{name}' custom validation error: {e}")

        return errors

    def _validate_type(self, value: Any, expected_type: str) -> bool:
        """Validate that value matches expected type."""
        if expected_type == 'string':
            return isinstance(value, str)
        elif expected_type == 'integer':
            return isinstance(value, int) and not isinstance(value, bool)
        elif expected_type == 'number':
            return isinstance(value, (int, float)) and not isinstance(value, bool)
        elif expected_type == 'boolean':
            return isinstance(value, bool)
        elif expected_type == 'array':
            return isinstance(value, list)
        elif expected_type == 'object':
            return isinstance(value, dict)
        else:
            return True  # Unknown types pass validation


@dataclass
class ConfigurationSchema:
    """Main configuration schema containing all tool configurations."""
    version: str
    description: str = ""
    tools: Dict[str, ToolConfiguration] = field(default_factory=dict)
    global_parameters: Dict[str, ConfigurationParameter] = field(default_factory=dict)
    validation_rules: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if self.tools is None:
            self.tools = {}
        if self.global_parameters is None:
            self.global_parameters = {}
        if self.validation_rules is None:
            self.validation_rules = {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'version': self.version,
            'description': self.description,
            'tools': {k: v.to_dict() for k, v in self.tools.items()},
            'global_parameters': {k: v.to_dict() for k, v in self.global_parameters.items()},
            'validation_rules': self.validation_rules
        }

    def add_tool(self, tool_config: ToolConfiguration) -> None:
        """Add a tool configuration."""
        self.tools[tool_config.tool_name] = tool_config

    def get_tool(self, tool_name: str) -> ToolConfiguration:
        """Get tool configuration by name."""
        if tool_name not in self.tools:
            raise KeyError(f"Tool '{tool_name}' not found in configuration schema")
        return self.tools[tool_name]

    def validate_configuration(self, config_data: Dict[str, Any]) -> List[str]:
        """Validate configuration data against schema. Returns list of validation errors."""
        errors = []

        # Validate global parameters
        if 'global' in config_data:
            global_errors = self._validate_parameters(config_data['global'], self.global_parameters, 'global')
            errors.extend(global_errors)

        # Validate tool configurations
        if 'tools' in config_data:
            for tool_name, tool_config in config_data['tools'].items():
                if tool_name in self.tools:
                    tool_schema = self.tools[tool_name]
                    tool_errors = self._validate_parameters(tool_config, tool_schema.parameters, f"tools.{tool_name}")
                    errors.extend(tool_errors)

        return errors

    def _validate_parameters(self, param_values: Dict[str, Any], param_schemas: Dict[str, ConfigurationParameter], context: str) -> List[str]:
        """Validate parameter values against schemas."""
        errors = []

        for param_name, param_schema in param_schemas.items():
            if param_name not in param_values:
                if param_schema.required:
                    errors.append(f"Required parameter '{context}.{param_name}' is missing")
                continue

            param_value = param_values[param_name]
            param_errors = self._validate_parameter_value(f"{context}.{param_name}", param_value, param_schema)
            errors.extend(param_errors)

        return errors

    def _validate_parameter_value(self, name: str, value: Any, schema: ConfigurationParameter) -> List[str]:
        """Validate a single parameter value. Returns list of validation errors."""
        # Use the ToolConfiguration validation logic
        tool_config = ToolConfiguration("temp", "1.0.0")
        return tool_config._validate_parameter_value(name, value, schema)


class ConfigurationValidator:
    """Validates configuration files against schemas."""

    @staticmethod
    def validate_json_schema(schema_dict: Dict[str, Any]) -> bool:
        """Validate that schema dictionary is valid JSON Schema."""
        try:
            jsonschema.Draft7Validator.check_schema(schema_dict)
            return True
        except jsonschema.SchemaError as e:
            raise ValidationError(f"Invalid schema: {e.message}")

    @staticmethod
    def validate_configuration_against_schema(config_data: Dict[str, Any], schema: ConfigurationSchema) -> List[str]:
        """Validate configuration data against schema."""
        return schema.validate_configuration(config_data)

    @staticmethod
    def validate_parameter_value(value: Any, param_schema: ConfigurationParameter) -> List[str]:
        """Validate a single parameter value."""
        tool_config = ToolConfiguration("temp", "1.0.0")
        return tool_config._validate_parameter_value("param", value, param_schema)

    @staticmethod
    def generate_json_schema_from_config(config_schema: ConfigurationSchema) -> Dict[str, Any]:
        """Generate JSON Schema from ConfigurationSchema."""
        schema_dict = {
            '$schema': 'http://json-schema.org/draft-07/schema#',
            'type': 'object',
            'properties': {
                'global': {
                    'type': 'object',
                    'properties': {},
                    'additionalProperties': True
                },
                'tools': {
                    'type': 'object',
                    'patternProperties': {
                        '.*': {
                            'type': 'object',
                            'properties': {},
                            'additionalProperties': True
                        }
                    },
                    'additionalProperties': False
                }
            },
            'additionalProperties': False
        }

        # Add global parameter schemas
        for param_name, param_schema in config_schema.global_parameters.items():
            schema_dict['properties']['global']['properties'][param_name] = ConfigurationValidator._param_schema_to_json_schema(param_schema)

        # Add tool schemas
        for tool_name, tool_config in config_schema.tools.items():
            tool_schema = {'type': 'object', 'properties': {}, 'additionalProperties': True}
            for param_name, param_schema in tool_config.parameters.items():
                tool_schema['properties'][param_name] = ConfigurationValidator._param_schema_to_json_schema(param_schema)
            schema_dict['properties']['tools']['patternProperties']['.*'] = tool_schema

        return schema_dict

    @staticmethod
    def _param_schema_to_json_schema(param_schema: ConfigurationParameter) -> Dict[str, Any]:
        """Convert ConfigurationParameter to JSON Schema."""
        json_schema: Dict[str, Any] = {'type': param_schema.type}

        if param_schema.description:
            json_schema['description'] = param_schema.description

        if param_schema.default is not None:
            json_schema['default'] = param_schema.default

        if param_schema.choices:
            json_schema['enum'] = param_schema.choices

        if param_schema.minimum is not None:
            json_schema['minimum'] = param_schema.minimum

        if param_schema.maximum is not None:
            json_schema['maximum'] = param_schema.maximum

        if param_schema.min_length is not None:
            json_schema['minLength'] = param_schema.min_length

        if param_schema.max_length is not None:
            json_schema['maxLength'] = param_schema.max_length

        if param_schema.pattern:
            json_schema['pattern'] = param_schema.pattern

        if param_schema.items:
            json_schema['items'] = ConfigurationValidator._param_schema_to_json_schema(param_schema.items)

        if param_schema.properties:
            json_schema['properties'] = {}
            for prop_name, prop_schema in param_schema.properties.items():
                json_schema['properties'][prop_name] = ConfigurationValidator._param_schema_to_json_schema(prop_schema)
            json_schema['additionalProperties'] = param_schema.additional_properties

        return json_schema


# Predefined schemas for common tools
def create_chord_generator_schema() -> ToolConfiguration:
    """Create schema for chord progression generator."""
    parameters = {
        'key': ConfigurationParameter(
            name='key',
            type='string',
            description='Root key for the progression',
            required=True,
            choices=['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'],
            default='C'
        ),
        'mode': ConfigurationParameter(
            name='mode',
            type='string',
            description='Musical mode/scale',
            required=True,
            choices=['major', 'minor', 'dorian', 'phrygian', 'lydian', 'mixolydian', 'locrian', 'harmonic_minor'],
            default='major'
        ),
        'length': ConfigurationParameter(
            name='length',
            type='integer',
            description='Number of chords in the progression',
            required=True,
            minimum=4,
            maximum=32,
            default=8
        ),
        'complexity': ConfigurationParameter(
            name='complexity',
            type='integer',
            description='Harmonic complexity level',
            required=False,
            minimum=1,
            maximum=5,
            default=3
        ),
        'randomness': ConfigurationParameter(
            name='randomness',
            type='number',
            description='Balance between structure and creativity',
            required=False,
            minimum=0.0,
            maximum=1.0,
            default=0.5
        ),
        'output_format': ConfigurationParameter(
            name='output_format',
            type='string',
            description='Output format for the progression',
            required=False,
            choices=['midi', 'json', 'text'],
            default='midi'
        )
    }

    return ToolConfiguration(
        tool_name='chord_generator',
        version='1.0.0',
        description='Generates chord progressions based on musical parameters',
        parameters=parameters,
        supported_formats=['midi', 'json', 'text'],
        category='generation'
    )


def create_vectorizer_schema() -> ToolConfiguration:
    """Create schema for MIDI vectorizer."""
    parameters = {
        'input_file': ConfigurationParameter(
            name='input_file',
            type='string',
            description='Path to input MIDI file',
            required=False,
            pattern=r'.*\.(mid|midi)$'
        ),
        'output_format': ConfigurationParameter(
            name='output_format',
            type='string',
            description='Output format for vectors',
            required=False,
            choices=['json', 'csv', 'numpy'],
            default='json'
        ),
        'vector_type': ConfigurationParameter(
            name='vector_type',
            type='string',
            description='Type of vector representation',
            required=False,
            choices=['chroma', 'pitch_class', 'rhythm', 'full'],
            default='chroma'
        ),
        'window_size': ConfigurationParameter(
            name='window_size',
            type='integer',
            description='Analysis window size in beats',
            required=False,
            minimum=1,
            maximum=32,
            default=8
        ),
        'hop_length': ConfigurationParameter(
            name='hop_length',
            type='integer',
            description='Hop length between analysis windows',
            required=False,
            minimum=1,
            maximum=16,
            default=4
        )
    }

    return ToolConfiguration(
        tool_name='vectorizer',
        version='1.0.0',
        description='Converts MIDI files to vector representations for analysis',
        parameters=parameters,
        supported_formats=['json', 'csv', 'numpy'],
        category='analysis'
    )


def create_database_schema() -> ToolConfiguration:
    """Create schema for vector database operations."""
    parameters = {
        'database_path': ConfigurationParameter(
        name='database_path',
        type='string',
        description='Path to the vector database',
        required=False, default='~/.chordmaster/vectors'
    ),
        'operation': ConfigurationParameter(
            name='operation',
            type='string',
            description='Database operation to perform',
            required=True,
            choices=['search', 'add', 'remove', 'update', 'rebuild'],
            default='search'
        ),
        'query_vector': ConfigurationParameter(
            name='query_vector',
            type='array',
            description='Query vector for similarity search',
            required=False,
            items=ConfigurationParameter(name='value', type='number')
        ),
        'similarity_threshold': ConfigurationParameter(
            name='similarity_threshold',
            type='number',
            description='Similarity threshold for search results',
            required=False,
            minimum=0.0,
            maximum=1.0,
            default=0.7
        ),
        'max_results': ConfigurationParameter(
            name='max_results',
            type='integer',
            description='Maximum number of results to return',
            required=False,
            minimum=1,
            maximum=1000,
            default=10
        ),
        'metadata_filter': ConfigurationParameter(
            name='metadata_filter',
            type='object',
            description='Metadata filters for search',
            required=False,
            additional_properties=True
        )
    }

    return ToolConfiguration(
        tool_name='database',
        version='1.0.0',
        description='Manages vector database operations for similarity search',
        parameters=parameters,
        supported_formats=['json'],
        category='database'
    )
def create_qwen_vectorizer_schema() -> ToolConfiguration:
    """Create schema for Qwen embedding vectorizer."""
    parameters = {
        'base_url': ConfigurationParameter(
            name='base_url',
            type='string',
            description='Base URL for Qwen API endpoint',
            required=False,
            default='http://127.0.0.1:11434/v1',
            pattern=r'https?://.*'
        ),
        'model': ConfigurationParameter(
            name='model',
            type='string',
            description='Qwen embedding model to use',
            required=False,
            default='Qwen/Qwen3-Embedding-0.6B',
            choices=['Qwen/Qwen3-Embedding-0.6B', 'Qwen/Qwen2-Embedding-0.5B', 'text-embedding-ada-002']
        ),
        'api_key': ConfigurationParameter(
            name='api_key',
            type='string',
            description='API key for authentication (optional for local servers)',
            required=False,
            default=None
        ),
        'timeout': ConfigurationParameter(
            name='timeout',
            type='number',
            description='Request timeout in seconds',
            required=False,
            minimum=1.0,
            maximum=300.0,
            default=60.0
        ),
        'max_retries': ConfigurationParameter(
            name='max_retries',
            type='integer',
            description='Maximum number of retry attempts',
            required=False,
            minimum=0,
            maximum=10,
            default=5
        ),
        'batch_size': ConfigurationParameter(
            name='batch_size',
            type='integer',
            description='Batch size for processing multiple files',
            required=False,
            minimum=1,
            maximum=100,
            default=10
        ),
        'rate_limit_per_minute': ConfigurationParameter(
            name='rate_limit_per_minute',
            type='integer',
            description='Rate limit (requests per minute)',
            required=False,
            minimum=1,
            maximum=300,
            default=30
        ),
        'max_sequence_length': ConfigurationParameter(
            name='max_sequence_length',
            type='integer',
            description='Maximum sequence length for text preprocessing',
            required=False,
            minimum=64,
            maximum=2048,
            default=512
        ),
        'include_chord_names': ConfigurationParameter(
            name='include_chord_names',
            type='boolean',
            description='Include chord names in text preprocessing',
            required=False,
            default=True
        ),
        'include_chord_qualities': ConfigurationParameter(
            name='include_chord_qualities',
            type='boolean',
            description='Include chord qualities in text preprocessing',
            required=False,
            default=True
        ),
        'include_key_info': ConfigurationParameter(
            name='include_key_info',
            type='boolean',
            description='Include key information in text preprocessing',
            required=False,
            default=True
        ),
        'include_tempo_info': ConfigurationParameter(
            name='include_tempo_info',
            type='boolean',
            description='Include tempo information in text preprocessing',
            required=False,
            default=True
        ),
        'include_rhythm_info': ConfigurationParameter(
            name='include_rhythm_info',
            type='boolean',
            description='Include rhythm information in text preprocessing',
            required=False,
            default=True
        ),
        'include_metadata': ConfigurationParameter(
            name='include_metadata',
            type='boolean',
            description='Include file metadata in text preprocessing',
            required=False,
            default=True
        ),
        'normalize_vectors': ConfigurationParameter(
            name='normalize_vectors',
            type='boolean',
            description='Normalize embedding vectors to unit length',
            required=False,
            default=True
        ),
        'embedding_dim': ConfigurationParameter(
            name='embedding_dim',
            type='integer',
            description='Expected embedding dimension',
            required=False,
            minimum=256,
            maximum=4096,
            default=1024
        ),
        'retry_on_failure': ConfigurationParameter(
            name='retry_on_failure',
            type='boolean',
            description='Retry on API failures with exponential backoff',
            required=False,
            default=True
        ),
        'max_retry_delay': ConfigurationParameter(
            name='max_retry_delay',
            type='number',
            description='Maximum delay between retries in seconds',
            required=False,
            minimum=0.1,
            maximum=60.0,
            default=10.0
        ),
        'exponential_backoff': ConfigurationParameter(
            name='exponential_backoff',
            type='boolean',
            description='Use exponential backoff for retries',
            required=False,
            default=True
        )
    }

    return ToolConfiguration(
        tool_name='qwen_vectorizer',
        version='1.0.0',
        description='Qwen embedding vectorizer for MIDI files and chord sequences',
        parameters=parameters,
        supported_formats=['json', 'numpy', 'text'],
        category='embedding'
    )