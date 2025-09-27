"""
Schema Form Generator
Generates forms dynamically from JSON schema configurations
"""

import json
import logging
from typing import Dict, Any, List, Optional, Callable, Union
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Exception raised when validation fails"""
    pass


class FormFieldType(Enum):
    """Supported form field types"""
    STRING = "string"
    NUMBER = "number"
    INTEGER = "integer"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"
    SELECT = "select"
    MULTI_SELECT = "multi_select"
    SLIDER = "slider"
    RANGE_SLIDER = "range_slider"
    SWITCH = "switch"
    FILE = "file"


@dataclass
class ValidationRule:
    """Validation rule definition"""
    type: str
    required: bool = False
    minimum: Optional[Union[int, float]] = None
    maximum: Optional[Union[int, float]] = None
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    pattern: Optional[str] = None
    enum: Optional[List[Any]] = None
    default: Any = None
    custom_validator: Optional[Callable] = None


@dataclass
class FormField:
    """Form field definition"""
    name: str
    type: FormFieldType
    label: str
    description: Optional[str] = None
    validation: ValidationRule = field(default_factory=lambda: ValidationRule(type="string"))
    ui_config: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    conditional_visibility: Dict[str, Any] = field(default_factory=dict)
    value: Any = None
    error: Optional[str] = None


@dataclass
class FormSection:
    """Form section definition"""
    name: str
    label: str
    description: Optional[str] = None
    fields: List[str] = field(default_factory=list)
    collapsible: bool = False
    default_expanded: bool = True
    order: int = 0


@dataclass
class FormSchema:
    """Complete form schema definition"""
    name: str
    version: str = "1.0.0"
    description: Optional[str] = None
    fields: Dict[str, FormField] = field(default_factory=dict)
    sections: Dict[str, FormSection] = field(default_factory=dict)
    validation: Dict[str, Any] = field(default_factory=dict)
    layout: Dict[str, Any] = field(default_factory=dict)


class FieldRenderer(ABC):
    """Abstract base class for field renderers"""

    def __init__(self, field: FormField):
        self.field = field

    @abstractmethod
    def render(self) -> Dict[str, Any]:
        """Render the field to a component definition"""
        pass

    @abstractmethod
    def validate(self, value: Any) -> Optional[str]:
        """Validate the field value"""
        pass


class StringFieldRenderer(FieldRenderer):
    """Renderer for string fields"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "text_input",
            "label": self.field.label,
            "description": self.field.description,
            "placeholder": self.field.ui_config.get("placeholder", ""),
            "defaultValue": self.field.validation.default or "",
            "required": self.field.validation.required,
            "config": self.field.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.field.validation.required and (value is None or value == ""):
            return f"{self.field.label} is required"

        if isinstance(value, str):
            if self.field.validation.min_length and len(value) < self.field.validation.min_length:
                return f"{self.field.label} must be at least {self.field.validation.min_length} characters"
            if self.field.validation.max_length and len(value) > self.field.validation.max_length:
                return f"{self.field.label} must be at most {self.field.validation.max_length} characters"
            if self.field.validation.pattern and not self._matches_pattern(value, self.field.validation.pattern):
                return f"{self.field.label} format is invalid"

        return None

    def _matches_pattern(self, value: str, pattern: str) -> bool:
        import re
        try:
            return bool(re.match(pattern, value))
        except re.error:
            return False


class NumberFieldRenderer(FieldRenderer):
    """Renderer for number fields"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "number_input",
            "label": self.field.label,
            "description": self.field.description,
            "min": self.field.validation.minimum,
            "max": self.field.validation.maximum,
            "step": self.field.ui_config.get("step", 1),
            "defaultValue": self.field.validation.default or 0,
            "required": self.field.validation.required,
            "config": self.field.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.field.validation.required and value is None:
            return f"{self.field.label} is required"

        if value is not None:
            try:
                num_value = float(value)
                if self.field.validation.minimum is not None and num_value < self.field.validation.minimum:
                    return f"{self.field.label} must be at least {self.field.validation.minimum}"
                if self.field.validation.maximum is not None and num_value > self.field.validation.maximum:
                    return f"{self.field.label} must be at most {self.field.validation.maximum}"
            except (ValueError, TypeError):
                return f"{self.field.label} must be a valid number"

        return None


class BooleanFieldRenderer(FieldRenderer):
    """Renderer for boolean fields"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "checkbox",
            "label": self.field.label,
            "description": self.field.description,
            "defaultValue": self.field.validation.default or False,
            "required": self.field.validation.required,
            "config": self.field.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        # Boolean fields are typically always valid if present
        return None


class SelectFieldRenderer(FieldRenderer):
    """Renderer for select fields"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "select",
            "label": self.field.label,
            "description": self.field.description,
            "options": self.field.validation.enum or [],
            "defaultValue": self.field.validation.default,
            "required": self.field.validation.required,
            "multiple": self.field.ui_config.get("multiple", False),
            "config": self.field.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.field.validation.required and (value is None or value == ""):
            return f"{self.field.label} is required"

        if value is not None:
            options = self.field.validation.enum or []
            if isinstance(value, list):
                invalid_values = [v for v in value if v not in options]
                if invalid_values:
                    return f"{self.field.label} contains invalid values: {invalid_values}"
            else:
                if value not in options:
                    return f"{self.field.label} must be one of: {options}"

        return None


class SliderFieldRenderer(FieldRenderer):
    """Renderer for slider fields"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "slider",
            "label": self.field.label,
            "description": self.field.description,
            "min": self.field.validation.minimum,
            "max": self.field.validation.maximum,
            "step": self.field.ui_config.get("step", 1),
            "defaultValue": self.field.validation.default,
            "required": self.field.validation.required,
            "marks": self.field.ui_config.get("marks", []),
            "config": self.field.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.field.validation.required and value is None:
            return f"{self.field.label} is required"

        if value is not None:
            try:
                num_value = float(value)
                min_val = self.field.validation.minimum
                max_val = self.field.validation.maximum
                if min_val is not None and num_value < min_val:
                    return f"{self.field.label} must be at least {min_val}"
                if max_val is not None and num_value > max_val:
                    return f"{self.field.label} must be at most {max_val}"
            except (ValueError, TypeError):
                return f"{self.field.label} must be a valid number"

        return None


class SchemaFormGenerator:
    """Main form generator class"""

    def __init__(self):
        self.field_renderers: Dict[FormFieldType, type] = {
            FormFieldType.STRING: StringFieldRenderer,
            FormFieldType.NUMBER: NumberFieldRenderer,
            FormFieldType.INTEGER: NumberFieldRenderer,
            FormFieldType.BOOLEAN: BooleanFieldRenderer,
            FormFieldType.SELECT: SelectFieldRenderer,
            FormFieldType.MULTI_SELECT: SelectFieldRenderer,
            FormFieldType.SLIDER: SliderFieldRenderer,
            FormFieldType.RANGE_SLIDER: SliderFieldRenderer,
        }

    def load_schema(self, schema_path: str) -> FormSchema:
        """Load form schema from JSON file"""
        try:
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema_data = json.load(f)

            return self._parse_schema(schema_data)
        except Exception as e:
            logger.error(f"Failed to load schema from {schema_path}: {e}")
            raise

    def load_schema_from_dict(self, schema_data: Dict[str, Any]) -> FormSchema:
        """Load form schema from dictionary"""
        return self._parse_schema(schema_data)

    def _parse_schema(self, data: Dict[str, Any]) -> FormSchema:
        """Parse schema data into FormSchema object"""
        schema = FormSchema(
            name=data.get("name", "unnamed_form"),
            version=data.get("version", "1.0.0"),
            description=data.get("description", ""),
            validation=data.get("validation", {}),
            layout=data.get("layout", {})
        )

        # Parse fields
        for field_name, field_data in data.get("fields", {}).items():
            field = self._parse_field(field_name, field_data)
            schema.fields[field_name] = field

        # Parse sections
        for section_name, section_data in data.get("sections", {}).items():
            section = self._parse_section(section_name, section_data)
            schema.sections[section_name] = section

        return schema

    def _parse_field(self, name: str, data: Dict[str, Any]) -> FormField:
        """Parse field data into FormField object"""
        # Determine field type
        field_type_str = data.get("type", "string")
        try:
            field_type = FormFieldType(field_type_str)
        except ValueError:
            logger.warning(f"Unknown field type {field_type_str}, defaulting to string")
            field_type = FormFieldType.STRING

        # Parse validation rules
        validation_data = data.get("validation", {})
        validation = ValidationRule(
            type=field_type_str,
            required=validation_data.get("required", False),
            minimum=validation_data.get("minimum"),
            maximum=validation_data.get("maximum"),
            min_length=validation_data.get("min_length"),
            max_length=validation_data.get("max_length"),
            pattern=validation_data.get("pattern"),
            enum=validation_data.get("enum"),
            default=validation_data.get("default")
        )

        return FormField(
            name=name,
            type=field_type,
            label=data.get("label", name),
            description=data.get("description"),
            validation=validation,
            ui_config=data.get("ui_config", {}),
            dependencies=data.get("dependencies", []),
            conditional_visibility=data.get("conditional_visibility", {}),
            value=data.get("value")
        )

    def _parse_section(self, name: str, data: Dict[str, Any]) -> FormSection:
        """Parse section data into FormSection object"""
        return FormSection(
            name=name,
            label=data.get("label", name),
            description=data.get("description"),
            fields=data.get("fields", []),
            collapsible=data.get("collapsible", False),
            default_expanded=data.get("default_expanded", True),
            order=data.get("order", 0)
        )

    def generate_form(self, schema: FormSchema) -> Dict[str, Any]:
        """Generate form definition from schema"""
        form_def = {
            "name": schema.name,
            "version": schema.version,
            "description": schema.description,
            "sections": {},
            "fields": {},
            "layout": schema.layout,
            "validation": schema.validation
        }

        # Sort sections by order
        sorted_sections = sorted(schema.sections.values(), key=lambda s: s.order)

        for section in sorted_sections:
            section_def = {
                "label": section.label,
                "description": section.description,
                "collapsible": section.collapsible,
                "default_expanded": section.default_expanded,
                "fields": {}
            }

            # Add fields to section
            for field_name in section.fields:
                if field_name in schema.fields:
                    field = schema.fields[field_name]
                    renderer = self.field_renderers.get(field.type)
                    if renderer:
                        field_def = renderer(field).render()
                        section_def["fields"][field_name] = field_def
                    else:
                        logger.warning(f"No renderer available for field type {field.type}")

            form_def["sections"][section.name] = section_def

        # Add standalone fields (not in any section)
        for field_name, field in schema.fields.items():
            if not any(field_name in section.fields for section in schema.sections.values()):
                renderer = self.field_renderers.get(field.type)
                if renderer:
                    field_def = renderer(field).render()
                    form_def["fields"][field_name] = field_def

        return form_def

    def validate_form_data(self, schema: FormSchema, form_data: Dict[str, Any]) -> Dict[str, str]:
        """Validate form data against schema"""
        errors = {}

        for field_name, field in schema.fields.items():
            value = form_data.get(field_name, None)
            renderer = self.field_renderers.get(field.type)
            if renderer:
                error = renderer(field).validate(value)
                if error:
                    errors[field_name] = error

        return errors

    def get_field_dependencies(self, schema: FormSchema, field_name: str) -> List[str]:
        """Get all fields that this field depends on"""
        if field_name not in schema.fields:
            return []

        field = schema.fields[field_name]
        dependencies = list(field.dependencies)

        # Add transitive dependencies
        for dep in field.dependencies:
            dependencies.extend(self.get_field_dependencies(schema, dep))

        return list(set(dependencies))  # Remove duplicates

    def should_show_field(self, schema: FormSchema, field_name: str, form_data: Dict[str, Any]) -> bool:
        """Check if field should be visible based on conditions"""
        if field_name not in schema.fields:
            return True

        field = schema.fields[field_name]
        conditions = field.conditional_visibility.get("conditions", [])

        if not conditions:
            return True

        for condition in conditions:
            field_ref = condition.get("field")
            operator = condition.get("operator")
            expected_value = condition.get("value")

            if field_ref not in form_data:
                return False

            actual_value = form_data[field_ref]

            if operator == "equals" and actual_value != expected_value:
                return False
            elif operator == "not_equals" and actual_value == expected_value:
                return False
            elif operator == "in" and actual_value not in expected_value:
                return False
            elif operator == "not_in" and actual_value in expected_value:
                return False
            elif operator == "greater_than" and actual_value <= expected_value:
                return False
            elif operator == "less_than" and actual_value >= expected_value:
                return False

        return True