"""
Schema Loader
Loads schemas with inheritance and override support
"""

import json
import logging
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class SchemaFormat(Enum):
    """Supported schema formats"""
    JSON = "json"
    YAML = "yaml"


@dataclass
class SchemaInheritance:
    """Schema inheritance configuration"""
    parent: str
    extends: List[str]
    overrides: Dict[str, Any] = field(default_factory=dict)
    merge_strategy: str = "deep_merge"  # deep_merge, replace, shallow_merge


@dataclass
class SchemaMetadata:
    """Schema metadata"""
    name: str
    version: str = "1.0.0"
    description: Optional[str] = None
    author: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    inheritance: Optional[SchemaInheritance] = None
    dependencies: List[str] = field(default_factory=list)


class SchemaLoader:
    """Loads and processes schemas with inheritance support"""

    def __init__(self, schema_dir: Optional[str] = None):
        self.schema_dir = Path(schema_dir) if schema_dir else Path("chordmaster/gui/config")
        self.loaded_schemas: Dict[str, Dict[str, Any]] = {}
        self.schema_metadata: Dict[str, SchemaMetadata] = {}
        self.inheritance_cache: Dict[str, List[str]] = {}

        # Create schema directory if it doesn't exist
        self.schema_dir.mkdir(parents=True, exist_ok=True)

    def load_schema(self, schema_name: str, use_cache: bool = True) -> Dict[str, Any]:
        """Load a schema by name"""
        if use_cache and schema_name in self.loaded_schemas:
            logger.debug(f"Loading schema {schema_name} from cache")
            return self.loaded_schemas[schema_name]

        logger.info(f"Loading schema: {schema_name}")

        try:
            schema_data = self._load_schema_file(schema_name)
            if not schema_data:
                raise FileNotFoundError(f"Schema {schema_name} not found")

            # Process inheritance
            processed_schema = self._process_inheritance(schema_name, schema_data)

            # Cache the result
            self.loaded_schemas[schema_name] = processed_schema

            return processed_schema

        except Exception as e:
            logger.error(f"Failed to load schema {schema_name}: {e}")
            raise

    def _load_schema_file(self, schema_name: str) -> Optional[Dict[str, Any]]:
        """Load schema from file"""
        # Try different extensions
        for ext in ['.json', '.yaml', '.yml']:
            file_path = self.schema_dir / f"{schema_name}{ext}"
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        if ext == '.json':
                            return json.load(f)
                        else:
                            import yaml
                            return yaml.safe_load(f)
                except Exception as e:
                    logger.error(f"Error loading {file_path}: {e}")
                    continue

        return None

    def _process_inheritance(self, schema_name: str, schema_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process schema inheritance"""
        metadata = self._extract_metadata(schema_name, schema_data)
        self.schema_metadata[schema_name] = metadata

        if not metadata.inheritance:
            return schema_data

        inheritance = metadata.inheritance
        processed_schema = schema_data.copy()

        # Load and merge parent schemas
        for parent in inheritance.extends:
            try:
                parent_schema = self.load_schema(parent, use_cache=False)
                processed_schema = self._merge_schemas(parent_schema, processed_schema, inheritance.merge_strategy)
            except Exception as e:
                logger.warning(f"Failed to load parent schema {parent}: {e}")

        # Apply overrides
        processed_schema = self._merge_schemas(processed_schema, inheritance.overrides, "replace")

        return processed_schema

    def _extract_metadata(self, schema_name: str, schema_data: Dict[str, Any]) -> SchemaMetadata:
        """Extract metadata from schema"""
        metadata_section = schema_data.get("_metadata", {})
        inheritance_section = schema_data.get("_inheritance", {})

        inheritance = None
        if inheritance_section:
            inheritance = SchemaInheritance(
                parent=inheritance_section.get("parent"),
                extends=inheritance_section.get("extends", []),
                overrides=inheritance_section.get("overrides", {}),
                merge_strategy=inheritance_section.get("merge_strategy", "deep_merge")
            )

        return SchemaMetadata(
            name=metadata_section.get("name", schema_name),
            version=metadata_section.get("version", "1.0.0"),
            description=metadata_section.get("description"),
            author=metadata_section.get("author"),
            tags=metadata_section.get("tags", []),
            inheritance=inheritance,
            dependencies=metadata_section.get("dependencies", [])
        )

    def _merge_schemas(self, base: Dict[str, Any], override: Dict[str, Any], strategy: str) -> Dict[str, Any]:
        """Merge two schemas using the specified strategy"""
        if strategy == "replace":
            return override.copy()
        elif strategy == "shallow_merge":
            merged = base.copy()
            merged.update(override)
            return merged
        elif strategy == "deep_merge":
            return self._deep_merge(base, override)
        else:
            logger.warning(f"Unknown merge strategy: {strategy}, using shallow_merge")
            return self._shallow_merge(base, override)

    def _deep_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Deep merge two dictionaries"""
        merged = base.copy()

        for key, value in override.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._deep_merge(merged[key], value)
            else:
                merged[key] = value

        return merged

    def _shallow_merge(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """Shallow merge two dictionaries"""
        merged = base.copy()
        merged.update(override)
        return merged

    def create_inherited_schema(self, base_schema: str, new_schema: str,
                              extends: List[str], overrides: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create a new schema that inherits from existing schemas"""
        # Load base schema
        base_data = self.load_schema(base_schema)

        # Create inheritance metadata
        inheritance = SchemaInheritance(
            parent=base_schema,
            extends=extends,
            overrides=overrides or {}
        )

        # Create new schema data
        new_schema_data = {
            "_metadata": {
                "name": new_schema,
                "version": "1.0.0",
                "description": f"Schema {new_schema} extending {base_schema}",
                "inheritance": {
                    "parent": base_schema,
                    "extends": extends,
                    "overrides": overrides or {},
                    "merge_strategy": "deep_merge"
                }
            },
            **base_data
        }

        # Add inheritance section
        new_schema_data["_inheritance"] = {
            "parent": base_schema,
            "extends": extends,
            "overrides": overrides or {},
            "merge_strategy": "deep_merge"
        }

        return new_schema_data

    def save_schema(self, schema_name: str, schema_data: Dict[str, Any],
                   format: SchemaFormat = SchemaFormat.JSON):
        """Save schema to file"""
        file_path = self.schema_dir / f"{schema_name}.{format.value}"

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                if format == SchemaFormat.JSON:
                    json.dump(schema_data, f, indent=2)
                else:
                    import yaml
                    yaml.dump(schema_data, f, default_flow_style=False)

            logger.info(f"Saved schema {schema_name} to {file_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to save schema {schema_name}: {e}")
            return False

    def validate_schema(self, schema_data: Dict[str, Any]) -> List[str]:
        """Validate schema structure"""
        errors = []

        # Check for required sections
        required_sections = ["components", "parameters"]
        for section in required_sections:
            if section not in schema_data:
                errors.append(f"Missing required section: {section}")

        # Validate components section
        if "components" in schema_data:
            for comp_name, comp_data in schema_data["components"].items():
                if not isinstance(comp_data, dict):
                    errors.append(f"Component {comp_name} must be a dictionary")
                    continue

                # Check required component fields
                if "type" not in comp_data:
                    errors.append(f"Component {comp_name} missing type")
                if "props" not in comp_data:
                    errors.append(f"Component {comp_name} missing props")

        # Validate parameters section
        if "parameters" in schema_data:
            for param_name, param_data in schema_data["parameters"].items():
                if not isinstance(param_data, dict):
                    errors.append(f"Parameter {param_name} must be a dictionary")
                    continue

                # Check required parameter fields
                if "type" not in param_data:
                    errors.append(f"Parameter {param_name} missing type")
                if "validation" not in param_data:
                    errors.append(f"Parameter {param_name} missing validation")

        # Validate inheritance if present
        if "_inheritance" in schema_data:
            inheritance = schema_data["_inheritance"]
            if "extends" in inheritance:
                extends = inheritance["extends"]
                if not isinstance(extends, list):
                    errors.append("Inheritance extends must be a list")
                else:
                    for parent in extends:
                        if not isinstance(parent, str):
                            errors.append(f"Parent schema name must be string: {parent}")

        return errors

    def get_schema_dependencies(self, schema_name: str) -> List[str]:
        """Get all dependencies for a schema"""
        if schema_name not in self.inheritance_cache:
            self._build_dependency_cache(schema_name)

        return self.inheritance_cache.get(schema_name, [])

    def _build_dependency_cache(self, schema_name: str):
        """Build dependency cache for a schema"""
        dependencies = []

        try:
            schema_data = self._load_schema_file(schema_name)
            if schema_data:
                metadata = self._extract_metadata(schema_name, schema_data)
                if metadata.inheritance:
                    dependencies.extend(metadata.inheritance.extends)

                    # Recursively get dependencies of parents
                    for parent in metadata.inheritance.extends:
                        if parent not in self.inheritance_cache:
                            self._build_dependency_cache(parent)
                        dependencies.extend(self.inheritance_cache.get(parent, []))
        except Exception as e:
            logger.warning(f"Failed to build dependency cache for {schema_name}: {e}")

        # Remove duplicates while preserving order
        seen = set()
        unique_deps = []
        for dep in dependencies:
            if dep not in seen:
                seen.add(dep)
                unique_deps.append(dep)

        self.inheritance_cache[schema_name] = unique_deps

    def get_schema_metadata(self, schema_name: str) -> Optional[SchemaMetadata]:
        """Get metadata for a schema"""
        if schema_name in self.schema_metadata:
            return self.schema_metadata[schema_name]

        try:
            schema_data = self._load_schema_file(schema_name)
            if schema_data:
                metadata = self._extract_metadata(schema_name, schema_data)
                self.schema_metadata[schema_name] = metadata
                return metadata
        except Exception as e:
            logger.warning(f"Failed to get metadata for {schema_name}: {e}")

        return None

    def list_schemas(self) -> List[str]:
        """List all available schemas"""
        schemas = []

        if self.schema_dir.exists():
            for file_path in self.schema_dir.glob("*.json"):
                schema_name = file_path.stem
                if schema_name not in schemas:
                    schemas.append(schema_name)

            for file_path in self.schema_dir.glob("*.yaml"):
                schema_name = file_path.stem
                if schema_name not in schemas:
                    schemas.append(schema_name)

            for file_path in self.schema_dir.glob("*.yml"):
                schema_name = file_path.stem
                if schema_name not in schemas:
                    schemas.append(schema_name)

        return sorted(schemas)

    def clear_cache(self):
        """Clear all caches"""
        self.loaded_schemas.clear()
        self.schema_metadata.clear()
        self.inheritance_cache.clear()
        logger.info("Cleared schema caches")

    def preload_schemas(self, schema_names: List[str]):
        """Preload multiple schemas"""
        for schema_name in schema_names:
            try:
                self.load_schema(schema_name, use_cache=False)
            except Exception as e:
                logger.warning(f"Failed to preload schema {schema_name}: {e}")

    def get_schema_stats(self) -> Dict[str, Any]:
        """Get statistics about loaded schemas"""
        return {
            "loaded_schemas": len(self.loaded_schemas),
            "cached_metadata": len(self.schema_metadata),
            "cached_dependencies": len(self.inheritance_cache),
            "available_schemas": len(self.list_schemas())
        }