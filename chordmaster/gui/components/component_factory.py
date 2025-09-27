"""
Component Factory
Creates UI components from schemas and manages component lifecycle
"""

import json
import logging
from typing import Dict, Any, List, Optional, Callable, Union, Type
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class ComponentType(Enum):
    """Supported component types"""
    LAYOUT = "layout"
    CONTAINER = "container"
    CONTROL = "control"
    DISPLAY = "display"
    INPUT = "input"
    SPECIALIZED = "specialized"
    CUSTOM = "custom"


class ComponentState(Enum):
    """Component lifecycle states"""
    CREATED = "created"
    INITIALIZED = "initialized"
    RENDERED = "rendered"
    UPDATED = "updated"
    DESTROYED = "destroyed"


@dataclass
class ComponentDefinition:
    """Definition of a reusable component"""
    name: str
    type: ComponentType
    description: Optional[str] = None
    props: Dict[str, Any] = field(default_factory=dict)
    default_props: Dict[str, Any] = field(default_factory=dict)
    events: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    version: str = "1.0.0"
    author: Optional[str] = None
    tags: List[str] = field(default_factory=list)


@dataclass
class ComponentInstance:
    """Instance of a created component"""
    id: str
    name: str
    type: ComponentType
    props: Dict[str, Any]
    state: ComponentState = ComponentState.CREATED
    parent: Optional[str] = None
    children: List[str] = field(default_factory=list)
    event_handlers: Dict[str, List[Callable]] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseComponent(ABC):
    """Abstract base class for all components"""

    def __init__(self, name: str, definition: ComponentDefinition):
        self.name = name
        self.definition = definition
        self.instance = None
        self.props = {**definition.default_props}
        self.state = ComponentState.CREATED
        self.event_handlers: Dict[str, List[Callable]] = {}

    @abstractmethod
    def render(self) -> Dict[str, Any]:
        """Render the component to a UI definition"""
        pass

    @abstractmethod
    def update_props(self, props: Dict[str, Any]):
        """Update component properties"""
        pass

    def add_event_handler(self, event: str, handler: Callable):
        """Add an event handler"""
        if event not in self.event_handlers:
            self.event_handlers[event] = []
        if handler not in self.event_handlers[event]:
            self.event_handlers[event].append(handler)

    def remove_event_handler(self, event: str, handler: Callable):
        """Remove an event handler"""
        if event in self.event_handlers and handler in self.event_handlers[event]:
            self.event_handlers[event].remove(handler)

    def trigger_event(self, event: str, *args, **kwargs):
        """Trigger an event"""
        if event in self.event_handlers:
            for handler in self.event_handlers[event]:
                try:
                    handler(self, *args, **kwargs)
                except Exception as e:
                    logger.error(f"Error in event handler for {event}: {e}")

    def destroy(self):
        """Destroy the component"""
        self.state = ComponentState.DESTROYED
        self.event_handlers.clear()

    def get_prop(self, key: str, default: Any = None) -> Any:
        """Get a component property"""
        return self.props.get(key, default)

    def set_prop(self, key: str, value: Any):
        """Set a component property"""
        self.props[key] = value
        self.on_prop_change(key, value)

    def on_prop_change(self, key: str, value: Any):
        """Called when a property changes"""
        pass


class LayoutComponent(BaseComponent):
    """Base class for layout components"""

    def __init__(self, name: str, definition: ComponentDefinition):
        super().__init__(name, definition)
        self.children: List[BaseComponent] = []
        self.layout_props = {}

    def add_child(self, component: BaseComponent):
        """Add a child component"""
        self.children.append(component)
        component.instance.parent = self.instance.id if self.instance else None

    def remove_child(self, component: BaseComponent):
        """Remove a child component"""
        if component in self.children:
            self.children.remove(component)
            component.instance.parent = None

    def render(self) -> Dict[str, Any]:
        return {
            "type": "layout",
            "name": self.name,
            "props": self.props,
            "children": [child.render() for child in self.children],
            "layout": self.layout_props
        }


class ContainerComponent(BaseComponent):
    """Base class for container components"""

    def __init__(self, name: str, definition: ComponentDefinition):
        super().__init__(name, definition)
        self.content: List[BaseComponent] = []
        self.container_props = {}

    def set_content(self, components: List[BaseComponent]):
        """Set container content"""
        self.content = components

    def add_content(self, component: BaseComponent):
        """Add content component"""
        self.content.append(component)

    def render(self) -> Dict[str, Any]:
        return {
            "type": "container",
            "name": self.name,
            "props": self.props,
            "content": [comp.render() for comp in self.content],
            "container_props": self.container_props
        }


class ControlComponent(BaseComponent):
    """Base class for control components"""

    def __init__(self, name: str, definition: ComponentDefinition):
        super().__init__(name, definition)
        self.value: Any = None
        self.validation_rules: List[Callable] = []
        self.error: Optional[str] = None

    def set_value(self, value: Any):
        """Set the control value"""
        old_value = self.value
        self.value = value
        self.validate()
        self.on_value_change(old_value, value)

    def get_value(self) -> Any:
        """Get the current value"""
        return self.value

    def validate(self) -> bool:
        """Validate the current value"""
        self.error = None
        for rule in self.validation_rules:
            try:
                result = rule(self.value)
                if isinstance(result, str):
                    self.error = result
                    return False
                elif result is False:
                    self.error = f"Validation failed for {self.name}"
                    return False
            except Exception as e:
                self.error = f"Validation error: {e}"
                return False
        return True

    def add_validation_rule(self, rule: Callable):
        """Add a validation rule"""
        self.validation_rules.append(rule)

    def on_value_change(self, old_value: Any, new_value: Any):
        """Called when value changes"""
        self.trigger_event("value_change", old_value, new_value)

    def render(self) -> Dict[str, Any]:
        return {
            "type": "control",
            "name": self.name,
            "props": self.props,
            "value": self.value,
            "error": self.error,
            "valid": self.error is None
        }


class SliderComponent(ControlComponent):
    """Slider control component"""

    def __init__(self, name: str, definition: ComponentDefinition):
        super().__init__(name, definition)
        self.min_value = self.props.get("min", 0)
        self.max_value = self.props.get("max", 100)
        self.step = self.props.get("step", 1)

    def update_props(self, props: Dict[str, Any]):
        super().update_props(props)
        self.min_value = props.get("min", self.min_value)
        self.max_value = props.get("max", self.max_value)
        self.step = props.get("step", self.step)

    def render(self) -> Dict[str, Any]:
        base_render = super().render()
        return {
            **base_render,
            "subtype": "slider",
            "min": self.min_value,
            "max": self.max_value,
            "step": self.step
        }


class SelectComponent(ControlComponent):
    """Select control component"""

    def __init__(self, name: str, definition: ComponentDefinition):
        super().__init__(name, definition)
        self.options = self.props.get("options", [])
        self.multiple = self.props.get("multiple", False)

    def update_props(self, props: Dict[str, Any]):
        super().update_props(props)
        self.options = props.get("options", self.options)
        self.multiple = props.get("multiple", self.multiple)

    def render(self) -> Dict[str, Any]:
        base_render = super().render()
        return {
            **base_render,
            "subtype": "select",
            "options": self.options,
            "multiple": self.multiple
        }


class ButtonComponent(ControlComponent):
    """Button control component"""

    def __init__(self, name: str, definition: ComponentDefinition):
        super().__init__(name, definition)
        self.label = self.props.get("label", name)
        self.variant = self.props.get("variant", "contained")
        self.action = self.props.get("action", "")

    def update_props(self, props: Dict[str, Any]):
        super().update_props(props)
        self.label = props.get("label", self.label)
        self.variant = props.get("variant", self.variant)
        self.action = props.get("action", self.action)

    def on_click(self):
        """Handle button click"""
        self.trigger_event("click", self.action)

    def render(self) -> Dict[str, Any]:
        base_render = super().render()
        return {
            **base_render,
            "subtype": "button",
            "label": self.label,
            "variant": self.variant,
            "action": self.action
        }


class FileUploadComponent(ControlComponent):
    """File upload component"""

    def __init__(self, name: str, definition: ComponentDefinition):
        super().__init__(name, definition)
        self.accepted_types = self.props.get("accepted_types", [])
        self.max_files = self.props.get("max_files", 10)
        self.max_file_size = self.props.get("max_file_size", 10485760)  # 10MB

    def update_props(self, props: Dict[str, Any]):
        super().update_props(props)
        self.accepted_types = props.get("accepted_types", self.accepted_types)
        self.max_files = props.get("max_files", self.max_files)
        self.max_file_size = props.get("max_file_size", self.max_file_size)

    def on_files_selected(self, files: List[Any]):
        """Handle file selection"""
        self.trigger_event("files_selected", files)

    def render(self) -> Dict[str, Any]:
        base_render = super().render()
        return {
            **base_render,
            "subtype": "file_upload",
            "accepted_types": self.accepted_types,
            "max_files": self.max_files,
            "max_file_size": self.max_file_size
        }


class ComponentRegistry:
    """Registry for component types and definitions"""

    def __init__(self):
        self.component_types: Dict[str, Type[BaseComponent]] = {
            "slider": SliderComponent,
            "select": SelectComponent,
            "button": ButtonComponent,
            "file_upload": FileUploadComponent,
        }
        self.component_definitions: Dict[str, ComponentDefinition] = {}
        self.instances: Dict[str, ComponentInstance] = {}

    def register_component_type(self, name: str, component_class: Type[BaseComponent]):
        """Register a new component type"""
        self.component_types[name] = component_class
        logger.info(f"Registered component type: {name}")

    def unregister_component_type(self, name: str):
        """Unregister a component type"""
        if name in self.component_types:
            del self.component_types[name]
            logger.info(f"Unregistered component type: {name}")

    def register_component_definition(self, definition: ComponentDefinition):
        """Register a component definition"""
        self.component_definitions[definition.name] = definition
        logger.info(f"Registered component definition: {definition.name}")

    def get_component_definition(self, name: str) -> Optional[ComponentDefinition]:
        """Get a component definition"""
        return self.component_definitions.get(name)

    def get_component_type(self, name: str) -> Optional[Type[BaseComponent]]:
        """Get a component type"""
        return self.component_types.get(name)

    def list_component_types(self) -> List[str]:
        """List all registered component types"""
        return list(self.component_types.keys())

    def list_component_definitions(self) -> List[str]:
        """List all registered component definitions"""
        return list(self.component_definitions.keys())


class ComponentFactory:
    """Factory for creating components from schemas"""

    def __init__(self, registry: Optional[ComponentRegistry] = None):
        self.registry = registry or ComponentRegistry()

    def create_component_from_definition(self, name: str, definition: ComponentDefinition,
                                       props: Optional[Dict[str, Any]] = None) -> BaseComponent:
        """Create a component from definition"""
        component_class = self.registry.get_component_type(definition.type.value if hasattr(definition.type, 'value') else str(definition.type))

        if not component_class:
            # Try to infer component type from name
            if 'slider' in name.lower():
                component_class = SliderComponent
            elif 'select' in name.lower():
                component_class = SelectComponent
            elif 'button' in name.lower():
                component_class = ButtonComponent
            elif 'file' in name.lower() or 'upload' in name.lower():
                component_class = FileUploadComponent
            else:
                # Default to control component
                component_class = ControlComponent

        component = component_class(name, definition)
        if props:
            component.props.update(props)

        return component

    def create_component_from_schema(self, schema: Dict[str, Any],
                                   component_name: str) -> BaseComponent:
        """Create a component from schema definition"""
        # Load component definition from schema
        components_section = schema.get("components", {})
        if component_name not in components_section:
            raise ValueError(f"Component {component_name} not found in schema")

        component_data = components_section[component_name]

        # Create component definition
        definition = ComponentDefinition(
            name=component_data.get("name", component_name),
            type=ComponentType(component_data.get("type", "control")),
            description=component_data.get("description"),
            props=component_data.get("props", {}),
            default_props=component_data.get("default_props", {}),
            events=component_data.get("events", []),
            dependencies=component_data.get("dependencies", []),
            version=component_data.get("version", "1.0.0"),
            author=component_data.get("author"),
            tags=component_data.get("tags", [])
        )

        self.registry.register_component_definition(definition)

        return self.create_component_from_definition(component_name, definition)

    def create_components_from_schema(self, schema_path: str) -> Dict[str, BaseComponent]:
        """Create all components from a schema file"""
        try:
            with open(schema_path, 'r', encoding='utf-8') as f:
                schema_data = json.load(f)

            return self.create_components_from_dict(schema_data)
        except Exception as e:
            logger.error(f"Failed to load component schema from {schema_path}: {e}")
            raise

    def create_components_from_dict(self, schema_data: Dict[str, Any]) -> Dict[str, BaseComponent]:
        """Create all components from schema dictionary"""
        components = {}

        for component_name, component_data in schema_data.get("components", {}).items():
            try:
                component = self.create_component_from_schema(schema_data, component_name)
                components[component_name] = component
            except Exception as e:
                logger.error(f"Failed to create component {component_name}: {e}")

        return components

    def create_layout_from_schema(self, schema_data: Dict[str, Any],
                                layout_name: str) -> LayoutComponent:
        """Create a layout component with children from schema"""
        layout = self.create_component_from_schema(schema_data, layout_name)

        if not isinstance(layout, LayoutComponent):
            raise ValueError(f"Component {layout_name} is not a layout component")

        # Add child components based on layout configuration
        layout_config = schema_data.get("layouts", {})
        if layout_name in layout_config:
            layout_sections = layout_config[layout_name].get("sections", [])

            for section_name in layout_sections:
                if section_name in schema_data.get("components", {}):
                    child_component = self.create_component_from_schema(schema_data, section_name)
                    layout.add_child(child_component)

        return layout

    def get_component_props_schema(self, component_name: str) -> Dict[str, Any]:
        """Get the props schema for a component"""
        definition = self.registry.get_component_definition(component_name)
        if not definition:
            return {}

        # Generate a JSON schema for the component props
        props_schema = {
            "type": "object",
            "properties": {},
            "required": []
        }

        for prop_name, prop_config in definition.props.items():
            props_schema["properties"][prop_name] = prop_config
            if prop_config.get("required", False):
                props_schema["required"].append(prop_name)

        return props_schema

    def validate_component_props(self, component_name: str, props: Dict[str, Any]) -> List[str]:
        """Validate component properties"""
        definition = self.registry.get_component_definition(component_name)
        if not definition:
            return [f"Component {component_name} not found"]

        errors = []

        # Check required props
        for prop_name, prop_config in definition.props.items():
            if prop_config.get("required", False) and prop_name not in props:
                errors.append(f"Required property {prop_name} is missing")

        # Type checking
        for prop_name, value in props.items():
            if prop_name in definition.props:
                expected_type = definition.props[prop_name].get("type")
                if expected_type:
                    if not self._validate_prop_type(value, expected_type):
                        errors.append(f"Property {prop_name} must be of type {expected_type}")

        return errors

    def _validate_prop_type(self, value: Any, expected_type: str) -> bool:
        """Validate property type"""
        type_checkers = {
            "string": lambda x: isinstance(x, str),
            "number": lambda x: isinstance(x, (int, float)),
            "integer": lambda x: isinstance(x, int),
            "boolean": lambda x: isinstance(x, bool),
            "array": lambda x: isinstance(x, list),
            "object": lambda x: isinstance(x, dict),
        }

        checker = type_checkers.get(expected_type)
        return checker(value) if checker else True

    def export_component_definitions(self) -> Dict[str, Any]:
        """Export all component definitions"""
        return {
            "component_types": list(self.registry.component_types.keys()),
            "components": {
                name: {
                    "name": defn.name,
                    "type": defn.type.value,
                    "description": defn.description,
                    "props": defn.props,
                    "default_props": defn.default_props,
                    "events": defn.events,
                    "dependencies": defn.dependencies,
                    "version": defn.version,
                    "author": defn.author,
                    "tags": defn.tags
                }
                for name, defn in self.registry.component_definitions.items()
            }
        }

    def import_component_definitions(self, definitions: Dict[str, Any]):
        """Import component definitions"""
        for name, def_data in definitions.get("components", {}).items():
            definition = ComponentDefinition(
                name=def_data["name"],
                type=ComponentType(def_data["type"]),
                description=def_data.get("description"),
                props=def_data.get("props", {}),
                default_props=def_data.get("default_props", {}),
                events=def_data.get("events", []),
                dependencies=def_data.get("dependencies", []),
                version=def_data.get("version", "1.0.0"),
                author=def_data.get("author"),
                tags=def_data.get("tags", [])
            )
            self.registry.register_component_definition(definition)