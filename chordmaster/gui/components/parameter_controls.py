"""
Parameter Controls
Dynamic parameter control generation and management
"""

import json
import logging
from typing import Dict, Any, List, Optional, Callable, Union, Type
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class ParameterType(Enum):
    """Supported parameter types"""
    STRING = "string"
    NUMBER = "number"
    INTEGER = "integer"
    BOOLEAN = "boolean"
    SELECT = "select"
    MULTI_SELECT = "multi_select"
    SLIDER = "slider"
    RANGE_SLIDER = "range_slider"
    SWITCH = "switch"
    FILE = "file"
    COLOR = "color"
    DATE = "date"
    TIME = "time"
    DATETIME = "datetime"


class ControlEvent(Enum):
    """Parameter control events"""
    VALUE_CHANGED = "value_changed"
    VALIDATION_ERROR = "validation_error"
    DEPENDENCY_CHANGED = "dependency_changed"
    VISIBILITY_CHANGED = "visibility_changed"


@dataclass
class ParameterDefinition:
    """Definition of a parameter"""
    name: str
    type: ParameterType
    label: str
    description: Optional[str] = None
    default_value: Any = None
    required: bool = False
    read_only: bool = False
    hidden: bool = False
    group: Optional[str] = None
    order: int = 0
    dependencies: List[str] = field(default_factory=list)
    validation_rules: Dict[str, Any] = field(default_factory=dict)
    ui_config: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ControlState:
    """State of a parameter control"""
    value: Any = None
    error: Optional[str] = None
    warning: Optional[str] = None
    visible: bool = True
    enabled: bool = True
    loading: bool = False
    dirty: bool = False


class ParameterControl(ABC):
    """Abstract base class for parameter controls"""

    def __init__(self, definition: ParameterDefinition):
        self.definition = definition
        self.state = ControlState()
        self.event_handlers: Dict[ControlEvent, List[Callable]] = {
            ControlEvent.VALUE_CHANGED: [],
            ControlEvent.VALIDATION_ERROR: [],
            ControlEvent.DEPENDENCY_CHANGED: [],
            ControlEvent.VISIBILITY_CHANGED: []
        }

    @abstractmethod
    def render(self) -> Dict[str, Any]:
        """Render the control to a UI definition"""
        pass

    @abstractmethod
    def validate(self, value: Any) -> Optional[str]:
        """Validate the control value"""
        pass

    def set_value(self, value: Any):
        """Set the control value"""
        old_value = self.state.value
        self.state.value = value
        self.state.dirty = True

        # Validate the new value
        error = self.validate(value)
        self.state.error = error

        # Notify event handlers
        self._notify_handlers(ControlEvent.VALUE_CHANGED, old_value, value)
        if error:
            self._notify_handlers(ControlEvent.VALIDATION_ERROR, error, value)

    def get_value(self) -> Any:
        """Get the current value"""
        return self.state.value

    def update_visibility(self, visible: bool):
        """Update control visibility"""
        if self.state.visible != visible:
            self.state.visible = visible
            self._notify_handlers(ControlEvent.VISIBILITY_CHANGED, visible)

    def update_enabled(self, enabled: bool):
        """Update control enabled state"""
        self.state.enabled = enabled

    def add_event_handler(self, event: ControlEvent, handler: Callable):
        """Add an event handler"""
        if handler not in self.event_handlers[event]:
            self.event_handlers[event].append(handler)

    def remove_event_handler(self, event: ControlEvent, handler: Callable):
        """Remove an event handler"""
        if handler in self.event_handlers[event]:
            self.event_handlers[event].remove(handler)

    def _notify_handlers(self, event: ControlEvent, *args):
        """Notify all handlers for an event"""
        for handler in self.event_handlers[event]:
            try:
                handler(self, *args)
            except Exception as e:
                logger.error(f"Error in event handler for {event}: {e}")


class StringParameterControl(ParameterControl):
    """Control for string parameters"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "text_input",
            "label": self.definition.label,
            "description": self.definition.description,
            "placeholder": self.definition.ui_config.get("placeholder", ""),
            "defaultValue": self.definition.default_value or "",
            "required": self.definition.required,
            "multiline": self.definition.ui_config.get("multiline", False),
            "rows": self.definition.ui_config.get("rows", 4),
            "maxLength": self.definition.validation_rules.get("max_length"),
            "pattern": self.definition.validation_rules.get("pattern"),
            "config": self.definition.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.definition.required and (value is None or value == ""):
            return f"{self.definition.label} is required"

        if value:
            if isinstance(value, str):
                # Check length constraints
                max_length = self.definition.validation_rules.get("max_length")
                if max_length and len(value) > max_length:
                    return f"{self.definition.label} must be at most {max_length} characters"

                min_length = self.definition.validation_rules.get("min_length")
                if min_length and len(value) < min_length:
                    return f"{self.definition.label} must be at least {min_length} characters"

                # Check pattern
                pattern = self.definition.validation_rules.get("pattern")
                if pattern:
                    import re
                    if not re.match(pattern, value):
                        return f"{self.definition.label} format is invalid"

            else:
                return f"{self.definition.label} must be text"

        return None


class NumberParameterControl(ParameterControl):
    """Control for numeric parameters"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "number_input",
            "label": self.definition.label,
            "description": self.definition.description,
            "min": self.definition.validation_rules.get("minimum"),
            "max": self.definition.validation_rules.get("maximum"),
            "step": self.definition.ui_config.get("step", 1),
            "defaultValue": self.definition.default_value or 0,
            "required": self.definition.required,
            "precision": self.definition.ui_config.get("precision", 0),
            "config": self.definition.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.definition.required and value is None:
            return f"{self.definition.label} is required"

        if value is not None:
            try:
                # Convert to appropriate numeric type
                if self.definition.type == ParameterType.INTEGER:
                    num_value = int(value)
                else:
                    num_value = float(value)

                # Check range constraints
                minimum = self.definition.validation_rules.get("minimum")
                if minimum is not None and num_value < minimum:
                    return f"{self.definition.label} must be at least {minimum}"

                maximum = self.definition.validation_rules.get("maximum")
                if maximum is not None and num_value > maximum:
                    return f"{self.definition.label} must be at most {maximum}"

            except (ValueError, TypeError):
                return f"{self.definition.label} must be a valid number"

        return None


class BooleanParameterControl(ParameterControl):
    """Control for boolean parameters"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "switch",
            "label": self.definition.label,
            "description": self.definition.description,
            "defaultValue": self.definition.default_value or False,
            "required": self.definition.required,
            "config": self.definition.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        # Boolean values are always valid if present
        return None


class SelectParameterControl(ParameterControl):
    """Control for select parameters"""

    def render(self) -> Dict[str, Any]:
        options = self.definition.validation_rules.get("options", [])
        if not options and self.definition.validation_rules.get("enum"):
            options = self.definition.validation_rules["enum"]

        return {
            "type": "select",
            "label": self.definition.label,
            "description": self.definition.description,
            "options": options,
            "defaultValue": self.definition.default_value,
            "required": self.definition.required,
            "multiple": self.definition.type == ParameterType.MULTI_SELECT,
            "showSearch": self.definition.ui_config.get("show_search", False),
            "allowClear": self.definition.ui_config.get("allow_clear", False),
            "config": self.definition.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.definition.required and (value is None or value == ""):
            return f"{self.definition.label} is required"

        if value is not None:
            options = self.definition.validation_rules.get("options", [])
            if not options and self.definition.validation_rules.get("enum"):
                options = self.definition.validation_rules["enum"]

            if self.definition.type == ParameterType.MULTI_SELECT:
                if not isinstance(value, list):
                    return f"{self.definition.label} must be a list of values"
                invalid_values = [v for v in value if v not in options]
                if invalid_values:
                    return f"{self.definition.label} contains invalid values: {invalid_values}"
            else:
                if value not in options:
                    return f"{self.definition.label} must be one of: {options}"

        return None


class SliderParameterControl(ParameterControl):
    """Control for slider parameters"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "slider",
            "label": self.definition.label,
            "description": self.definition.description,
            "min": self.definition.validation_rules.get("minimum"),
            "max": self.definition.validation_rules.get("maximum"),
            "step": self.definition.ui_config.get("step", 1),
            "defaultValue": self.definition.default_value,
            "required": self.definition.required,
            "marks": self.definition.ui_config.get("marks", {}),
            "vertical": self.definition.ui_config.get("vertical", False),
            "tooltip": self.definition.ui_config.get("tooltip", True),
            "config": self.definition.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.definition.required and value is None:
            return f"{self.definition.label} is required"

        if value is not None:
            try:
                num_value = float(value)
                minimum = self.definition.validation_rules.get("minimum")
                if minimum is not None and num_value < minimum:
                    return f"{self.definition.label} must be at least {minimum}"

                maximum = self.definition.validation_rules.get("maximum")
                if maximum is not None and num_value > maximum:
                    return f"{self.definition.label} must be at most {maximum}"

            except (ValueError, TypeError):
                return f"{self.definition.label} must be a valid number"

        return None


class RangeSliderParameterControl(ParameterControl):
    """Control for range slider parameters"""

    def render(self) -> Dict[str, Any]:
        return {
            "type": "range_slider",
            "label": self.definition.label,
            "description": self.definition.description,
            "min": self.definition.validation_rules.get("minimum"),
            "max": self.definition.validation_rules.get("maximum"),
            "step": self.definition.ui_config.get("step", 1),
            "defaultValue": self.definition.default_value or [0, 100],
            "required": self.definition.required,
            "marks": self.definition.ui_config.get("marks", {}),
            "vertical": self.definition.ui_config.get("vertical", False),
            "tooltip": self.definition.ui_config.get("tooltip", True),
            "config": self.definition.ui_config
        }

    def validate(self, value: Any) -> Optional[str]:
        if self.definition.required and (value is None or len(value) != 2):
            return f"{self.definition.label} requires a valid range"

        if value is not None and isinstance(value, list) and len(value) == 2:
            try:
                min_val, max_val = float(value[0]), float(value[1])
                minimum = self.definition.validation_rules.get("minimum")
                if minimum is not None and (min_val < minimum or max_val < minimum):
                    return f"{self.definition.label} range must be at least {minimum}"

                maximum = self.definition.validation_rules.get("maximum")
                if maximum is not None and (min_val > maximum or max_val > maximum):
                    return f"{self.definition.label} range must be at most {maximum}"

                if min_val >= max_val:
                    return f"{self.definition.label} minimum value must be less than maximum value"

            except (ValueError, TypeError):
                return f"{self.definition.label} range must contain valid numbers"

        return None


class ParameterControlFactory:
    """Factory for creating parameter controls"""

    CONTROL_MAP: Dict[ParameterType, Type[ParameterControl]] = {
        ParameterType.STRING: StringParameterControl,
        ParameterType.NUMBER: NumberParameterControl,
        ParameterType.INTEGER: NumberParameterControl,
        ParameterType.BOOLEAN: BooleanParameterControl,
        ParameterType.SELECT: SelectParameterControl,
        ParameterType.MULTI_SELECT: SelectParameterControl,
        ParameterType.SLIDER: SliderParameterControl,
        ParameterType.RANGE_SLIDER: RangeSliderParameterControl,
        ParameterType.SWITCH: BooleanParameterControl,
    }

    @classmethod
    def create_control(cls, definition: ParameterDefinition) -> ParameterControl:
        """Create a parameter control from definition"""
        control_class = cls.CONTROL_MAP.get(definition.type)
        if not control_class:
            logger.warning(f"No control class for parameter type {definition.type}, using string control")
            control_class = StringParameterControl

        return control_class(definition)

    @classmethod
    def create_controls_from_schema(cls, schema_path: str) -> Dict[str, ParameterControl]:
        """Create controls from a schema file"""
        try:
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema_data = json.load(f)

            return cls.create_controls_from_dict(schema_data)
        except Exception as e:
            logger.error(f"Failed to load parameter schema from {schema_path}: {e}")
            raise

    @classmethod
    def create_controls_from_dict(cls, schema_data: Dict[str, Any]) -> Dict[str, ParameterControl]:
        """Create controls from schema dictionary"""
        controls = {}

        # Process parameters
        parameters_data = schema_data.get("parameters", {})
        for param_name, param_data in parameters_data.items():
            definition = cls._parse_parameter_definition(param_name, param_data)
            control = cls.create_control(definition)
            controls[param_name] = control

        return controls

    @classmethod
    def _parse_parameter_definition(cls, name: str, data: Dict[str, Any]) -> ParameterDefinition:
        """Parse parameter definition from data"""
        # Determine parameter type
        param_type_str = data.get("type", "string")
        try:
            param_type = ParameterType(param_type_str)
        except ValueError:
            logger.warning(f"Unknown parameter type {param_type_str}, defaulting to string")
            param_type = ParameterType.STRING

        # Parse validation rules
        validation_rules = data.get("validation", {})

        return ParameterDefinition(
            name=name,
            type=param_type,
            label=data.get("label", name),
            description=data.get("description"),
            default_value=data.get("default_value") or validation_rules.get("default"),
            required=validation_rules.get("required", False),
            read_only=data.get("read_only", False),
            hidden=data.get("hidden", False),
            group=data.get("group"),
            order=data.get("order", 0),
            dependencies=data.get("dependencies", []),
            validation_rules=validation_rules,
            ui_config=data.get("ui_config", {}),
            metadata=data.get("metadata", {})
        )


class ParameterGroup:
    """Group of related parameters"""

    def __init__(self, name: str, label: str, description: Optional[str] = None):
        self.name = name
        self.label = label
        self.description = description
        self.parameters: Dict[str, ParameterControl] = {}
        self.collapsible: bool = False
        self.default_expanded: bool = True
        self.order: int = 0

    def add_parameter(self, control: ParameterControl):
        """Add a parameter to this group"""
        self.parameters[control.definition.name] = control

    def remove_parameter(self, name: str):
        """Remove a parameter from this group"""
        if name in self.parameters:
            del self.parameters[name]

    def get_parameter(self, name: str) -> Optional[ParameterControl]:
        """Get a parameter by name"""
        return self.parameters.get(name)

    def get_parameters(self) -> List[ParameterControl]:
        """Get all parameters in order"""
        return sorted(self.parameters.values(), key=lambda c: c.definition.order)


class ParameterManager:
    """Manager for parameter controls and groups"""

    def __init__(self):
        self.controls: Dict[str, ParameterControl] = {}
        self.groups: Dict[str, ParameterGroup] = {}
        self.event_handlers: Dict[ControlEvent, List[Callable]] = {
            ControlEvent.VALUE_CHANGED: [],
            ControlEvent.VALIDATION_ERROR: [],
            ControlEvent.DEPENDENCY_CHANGED: [],
            ControlEvent.VISIBILITY_CHANGED: []
        }

    def load_from_schema(self, schema_path: str):
        """Load parameters from schema file"""
        controls = ParameterControlFactory.create_controls_from_schema(schema_path)
        self.add_controls(controls)

    def load_from_dict(self, schema_data: Dict[str, Any]):
        """Load parameters from schema dictionary"""
        controls = ParameterControlFactory.create_controls_from_dict(schema_data)
        self.add_controls(controls)

    def add_controls(self, controls: Dict[str, ParameterControl]):
        """Add controls to the manager"""
        for name, control in controls.items():
            self.controls[name] = control

            # Add to group if specified
            group_name = control.definition.group
            if group_name:
                if group_name not in self.groups:
                    self.groups[group_name] = ParameterGroup(
                        group_name,
                        group_name,
                        f"Parameters for {group_name}"
                    )
                self.groups[group_name].add_parameter(control)

    def get_control(self, name: str) -> Optional[ParameterControl]:
        """Get a control by name"""
        return self.controls.get(name)

    def get_group(self, name: str) -> Optional[ParameterGroup]:
        """Get a parameter group by name"""
        return self.groups.get(name)

    def get_groups(self) -> List[ParameterGroup]:
        """Get all groups in order"""
        return sorted(self.groups.values(), key=lambda g: g.order)

    def set_parameter_value(self, name: str, value: Any):
        """Set a parameter value"""
        control = self.get_control(name)
        if control:
            control.set_value(value)

    def get_parameter_value(self, name: str) -> Any:
        """Get a parameter value"""
        control = self.get_control(name)
        return control.get_value() if control else None

    def get_all_values(self) -> Dict[str, Any]:
        """Get all parameter values"""
        return {name: control.get_value() for name, control in self.controls.items()}

    def validate_all(self) -> Dict[str, str]:
        """Validate all parameters"""
        errors = {}
        for name, control in self.controls.items():
            error = control.validate(control.get_value())
            if error:
                errors[name] = error
        return errors

    def update_dependencies(self):
        """Update parameter dependencies and visibility"""
        for name, control in self.controls.items():
            # Check if control should be visible based on dependencies
            visible = self._check_dependencies(control)
            control.update_visibility(visible)

    def _check_dependencies(self, control: ParameterControl) -> bool:
        """Check if control dependencies are satisfied"""
        for dep_name in control.definition.dependencies:
            dep_control = self.get_control(dep_name)
            if not dep_control:
                continue

            # Simple dependency check - control is visible if dependency has a value
            dep_value = dep_control.get_value()
            if dep_value is None or dep_value == "":
                return False

        return True

    def add_global_event_handler(self, event: ControlEvent, handler: Callable):
        """Add a global event handler"""
        if handler not in self.event_handlers[event]:
            self.event_handlers[event].append(handler)

    def export_configuration(self) -> Dict[str, Any]:
        """Export current configuration"""
        return {
            "parameters": self.get_all_values(),
            "validation_errors": self.validate_all(),
            "groups": {name: group.label for name, group in self.groups.items()}
        }

    def import_configuration(self, config: Dict[str, Any]):
        """Import configuration"""
        parameters = config.get("parameters", {})
        for name, value in parameters.items():
            self.set_parameter_value(name, value)