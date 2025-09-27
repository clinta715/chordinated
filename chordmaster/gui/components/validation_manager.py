"""
Validation Manager
Schema-based validation for GUI components and parameters
"""

import logging
import re
from typing import Dict, Any, List, Optional, Callable, Union, Type
from abc import ABC, abstractmethod
from dataclasses import dataclass, field as dataclass_field
from enum import Enum

logger = logging.getLogger(__name__)


class ValidationSeverity(Enum):
    """Validation message severity levels"""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class ValidationMessage:
    """Validation message"""
    field: str
    message: str
    severity: ValidationSeverity = ValidationSeverity.ERROR
    code: Optional[str] = None
    context: Dict[str, Any] = dataclass_field(default_factory=dict)


@dataclass
class ValidationResult:
    """Result of validation operation"""
    is_valid: bool = True
    messages: List[ValidationMessage] = dataclass_field(default_factory=list)
    warnings: List[ValidationMessage] = dataclass_field(default_factory=list)
    errors: List[ValidationMessage] = dataclass_field(default_factory=list)


class ValidationRule(ABC):
    """Abstract base class for validation rules"""

    def __init__(self, rule_type: str, message: str = ""):
        self.rule_type = rule_type
        self.message = message

    @abstractmethod
    def validate(self, value: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ValidationMessage]:
        """Validate a value and return a message if invalid"""
        pass

    def get_message(self, field_name: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Get formatted message for the rule"""
        return self.message.format(field=field_name, **(context or {}))


class RequiredRule(ValidationRule):
    """Rule that checks if a value is required"""

    def __init__(self, message: str = "{field} is required"):
        super().__init__("required", message)

    def validate(self, value: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ValidationMessage]:
        if value is None or value == "" or (isinstance(value, (list, dict)) and len(value) == 0):
            return ValidationMessage(
                field=(context or {}).get("field_name", ""),
                message=self.get_message((context or {}).get("field_name", ""), context),
                severity=ValidationSeverity.ERROR,
                code="REQUIRED"
            )
        return None


class TypeRule(ValidationRule):
    """Rule that checks value type"""

    def __init__(self, expected_type: str, message: str = "{field} must be of type {expected_type}"):
        super().__init__("type", message)
        self.expected_type = expected_type

    def validate(self, value: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ValidationMessage]:
        if value is None:
            return None  # Let required rule handle None values

        type_checkers = {
            "string": lambda x: isinstance(x, str),
            "number": lambda x: isinstance(x, (int, float)),
            "integer": lambda x: isinstance(x, int),
            "boolean": lambda x: isinstance(x, bool),
            "array": lambda x: isinstance(x, list),
            "object": lambda x: isinstance(x, dict),
        }

        checker = type_checkers.get(self.expected_type)
        if checker and not checker(value):
            return ValidationMessage(
                field=(context or {}).get("field_name", ""),
                message=self.get_message((context or {}).get("field_name", ""), {**(context or {}), "expected_type": self.expected_type}),
                severity=ValidationSeverity.ERROR,
                code="TYPE_MISMATCH"
            )
        return None


class RangeRule(ValidationRule):
    """Rule that checks numeric range"""

    def __init__(self, min_val: Optional[Union[int, float]] = None, max_val: Optional[Union[int, float]] = None,
                 message: str = "{field} must be between {min_val} and {max_val}"):
        super().__init__("range", message)
        self.min_val = min_val
        self.max_val = max_val

    def validate(self, value: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ValidationMessage]:
        if value is None:
            return None

        try:
            num_value = float(value)
            if self.min_val is not None and num_value < self.min_val:
                return ValidationMessage(
                    field=(context or {}).get("field_name", ""),
                    message=self.get_message((context or {}).get("field_name", ""),
                                             {**(context or {}), "min_val": self.min_val, "max_val": self.max_val}),
                    severity=ValidationSeverity.ERROR,
                    code="BELOW_MINIMUM"
                )
            if self.max_val is not None and num_value > self.max_val:
                return ValidationMessage(
                    field=(context or {}).get("field_name", ""),
                    message=self.get_message((context or {}).get("field_name", ""),
                                             {**(context or {}), "min_val": self.min_val, "max_val": self.max_val}),
                    severity=ValidationSeverity.ERROR,
                    code="ABOVE_MAXIMUM"
                )
        except (ValueError, TypeError):
            return ValidationMessage(
                field=(context or {}).get("field_name", ""),
                message=f"{(context or {}).get('field_name', '')} must be a valid number",
                severity=ValidationSeverity.ERROR,
                code="INVALID_NUMBER"
            )
        return None


class LengthRule(ValidationRule):
    """Rule that checks string or array length"""

    def __init__(self, min_length: Optional[int] = None, max_length: Optional[int] = None,
                 message: str = "{field} length must be between {min_length} and {max_length}"):
        super().__init__("length", message)
        self.min_length = min_length
        self.max_length = max_length

    def validate(self, value: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ValidationMessage]:
        if value is None:
            return None

        length = len(value) if hasattr(value, '__len__') else 0

        if self.min_length is not None and length < self.min_length:
            return ValidationMessage(
                field=(context or {}).get("field_name", ""),
                message=self.get_message((context or {}).get("field_name", ""),
                                         {**(context or {}), "min_length": self.min_length, "max_length": self.max_length}),
                severity=ValidationSeverity.ERROR,
                code="TOO_SHORT"
            )
        if self.max_length is not None and length > self.max_length:
            return ValidationMessage(
                field=(context or {}).get("field_name", ""),
                message=self.get_message((context or {}).get("field_name", ""),
                                         {**(context or {}), "min_length": self.min_length, "max_length": self.max_length}),
                severity=ValidationSeverity.ERROR,
                code="TOO_LONG"
            )
        return None


class PatternRule(ValidationRule):
    """Rule that checks string pattern with regex"""

    def __init__(self, pattern: str, message: str = "{field} format is invalid"):
        super().__init__("pattern", message)
        self.pattern = pattern
        self._compiled_pattern = None

    def validate(self, value: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ValidationMessage]:
        if value is None or not isinstance(value, str):
            return None

        if self._compiled_pattern is None:
            try:
                self._compiled_pattern = re.compile(self.pattern)
            except re.error as e:
                logger.error(f"Invalid regex pattern {self.pattern}: {e}")
                return ValidationMessage(
                    field=(context or {}).get("field_name", ""),
                    message=f"Invalid validation pattern for {(context or {}).get('field_name', '')}",
                    severity=ValidationSeverity.ERROR,
                    code="INVALID_PATTERN"
                )

        if not self._compiled_pattern.match(value):
            return ValidationMessage(
                field=(context or {}).get("field_name", ""),
                message=self.get_message((context or {}).get("field_name", ""), context),
                severity=ValidationSeverity.ERROR,
                code="PATTERN_MISMATCH"
            )
        return None


class EnumRule(ValidationRule):
    """Rule that checks if value is in allowed list"""

    def __init__(self, allowed_values: List[Any], message: str = "{field} must be one of: {allowed_values}"):
        super().__init__("enum", message)
        self.allowed_values = allowed_values

    def validate(self, value: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ValidationMessage]:
        if value is None:
            return None

        if value not in self.allowed_values:
            return ValidationMessage(
                field=(context or {}).get("field_name", ""),
                message=self.get_message((context or {}).get("field_name", ""),
                                         {**(context or {}), "allowed_values": self.allowed_values}),
                severity=ValidationSeverity.ERROR,
                code="INVALID_ENUM_VALUE"
            )
        return None


class CustomRule(ValidationRule):
    """Rule that uses a custom validation function"""

    def __init__(self, validator_func: Callable, message: str = "{field} failed custom validation"):
        super().__init__("custom", message)
        self.validator_func = validator_func

    def validate(self, value: Any, context: Optional[Dict[str, Any]] = None) -> Optional[ValidationMessage]:
        if value is None:
            return None

        try:
            result = self.validator_func(value, (context or {}))
            if result is False:
                return ValidationMessage(
                    field=(context or {}).get("field_name", ""),
                    message=self.get_message((context or {}).get("field_name", ""), context),
                    severity=ValidationSeverity.ERROR,
                    code="CUSTOM_VALIDATION_FAILED"
                )
            elif isinstance(result, str):
                return ValidationMessage(
                    field=(context or {}).get("field_name", ""),
                    message=result,
                    severity=ValidationSeverity.ERROR,
                    code="CUSTOM_VALIDATION_MESSAGE"
                )
            elif isinstance(result, ValidationMessage):
                return result
        except Exception as e:
            logger.error(f"Error in custom validator: {e}")
            return ValidationMessage(
                field=(context or {}).get("field_name", ""),
                message=f"Validation error for {(context or {}).get('field_name', '')}",
                severity=ValidationSeverity.ERROR,
                code="CUSTOM_VALIDATION_ERROR"
            )
        return None


class ValidationManager:
    """Manager for validation rules and operations"""

    def __init__(self):
        self.rule_types: Dict[str, Type[ValidationRule]] = {
            "required": RequiredRule,
            "type": TypeRule,
            "range": RangeRule,
            "length": LengthRule,
            "pattern": PatternRule,
            "enum": EnumRule,
            "custom": CustomRule,
        }
        self.validation_cache: Dict[str, List[ValidationRule]] = {}

    def create_rule(self, rule_type: str, **kwargs) -> ValidationRule:
        """Create a validation rule"""
        rule_class = self.rule_types.get(rule_type)
        if not rule_class:
            raise ValueError(f"Unknown validation rule type: {rule_type}")

        return rule_class(**kwargs)

    def create_rules_from_schema(self, schema: Dict[str, Any]) -> Dict[str, List[ValidationRule]]:
        """Create validation rules from schema"""
        rules_dict = {}

        for field_name, field_schema in schema.get("fields", {}).items():
            rules = self._create_field_rules(field_name, field_schema)
            if rules:
                rules_dict[field_name] = rules

        return rules_dict

    def _create_field_rules(self, field_name: str, field_schema: Dict[str, Any]) -> List[ValidationRule]:
        """Create validation rules for a field"""
        rules = []
        validation_config = field_schema.get("validation", {})

        # Required rule
        if validation_config.get("required", False):
            rules.append(self.create_rule("required"))

        # Type rule
        field_type = validation_config.get("type", "string")
        rules.append(self.create_rule("type", expected_type=field_type))

        # Range rule for numbers
        if field_type in ["number", "integer"]:
            min_val = validation_config.get("minimum")
            max_val = validation_config.get("maximum")
            if min_val is not None or max_val is not None:
                rules.append(self.create_rule("range", min_val=min_val, max_val=max_val))

        # Length rule for strings and arrays
        if field_type in ["string", "array"]:
            min_len = validation_config.get("min_length")
            max_len = validation_config.get("max_length")
            if min_len is not None or max_len is not None:
                rules.append(self.create_rule("length", min_length=min_len, max_length=max_len))

        # Pattern rule for strings
        if field_type == "string" and "pattern" in validation_config:
            rules.append(self.create_rule("pattern", pattern=validation_config["pattern"]))

        # Enum rule
        if "enum" in validation_config:
            rules.append(self.create_rule("enum", allowed_values=validation_config["enum"]))

        # Custom rule
        if "custom_validator" in validation_config:
            rules.append(self.create_rule("custom", validator_func=validation_config["custom_validator"]))

        return rules

    def validate_value(self, field_name: str, value: Any,
                       rules: Optional[List[ValidationRule]] = None,
                       context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        """Validate a single value against rules"""
        result = ValidationResult()
        context = context or {}
        context["field_name"] = field_name

        if rules is None:
            rules = self.validation_cache.get(field_name, [])

        for rule in rules:
            message = rule.validate(value, context)
            if message:
                result.is_valid = False
                if message.severity == ValidationSeverity.ERROR:
                    result.errors.append(message)
                elif message.severity == ValidationSeverity.WARNING:
                    result.warnings.append(message)
                result.messages.append(message)

        return result

    def validate_form(self, form_data: Dict[str, Any],
                      schema: Dict[str, Any]) -> Dict[str, ValidationResult]:
        """Validate form data against schema"""
        results = {}
        rules_dict = self.create_rules_from_schema(schema)

        for field_name in form_data.keys():
            rules = rules_dict.get(field_name, [])
            result = self.validate_value(field_name, form_data[field_name], rules)
            results[field_name] = result

        return results

    def validate_field_dependencies(self, field_name: str, form_data: Dict[str, Any],
                                    schema: Dict[str, Any]) -> List[ValidationMessage]:
        """Validate field dependencies and conditional logic"""
        messages = []

        if field_name not in schema.get("fields", {}):
            return messages

        field_schema = schema["fields"][field_name]
        dependencies = field_schema.get("dependencies", [])
        conditional = field_schema.get("conditional_visibility", {})

        # Check dependencies
        for dep_field in dependencies:
            if dep_field not in form_data or form_data[dep_field] is None:
                messages.append(ValidationMessage(
                    field=field_name,
                    message=f"Field {field_name} depends on {dep_field} which is not set",
                    severity=ValidationSeverity.WARNING,
                    code="DEPENDENCY_MISSING"
                ))

        # Check conditional visibility
        conditions = conditional.get("conditions", [])
        if conditions:
            for condition in conditions:
                field_ref = condition.get("field")
                operator = condition.get("operator", "equals")
                expected_value = condition.get("value")

                if field_ref in form_data:
                    actual_value = form_data[field_ref]
                    condition_met = self._check_condition(actual_value, operator, expected_value)

                    if not condition_met:
                        messages.append(ValidationMessage(
                            field=field_name,
                            message=f"Field {field_name} visibility condition not met",
                            severity=ValidationSeverity.INFO,
                            code="CONDITION_NOT_MET"
                        ))

        return messages

    def _check_condition(self, actual_value: Any, operator: str, expected_value: Any) -> bool:
        """Check if a condition is met"""
        if operator == "equals":
            return actual_value == expected_value
        elif operator == "not_equals":
            return actual_value != expected_value
        elif operator == "in":
            return actual_value in expected_value if isinstance(expected_value, (list, tuple)) else False
        elif operator == "not_in":
            return actual_value not in expected_value if isinstance(expected_value, (list, tuple)) else True
        elif operator == "greater_than":
            try:
                return float(actual_value) > float(expected_value)
            except (ValueError, TypeError):
                return False
        elif operator == "less_than":
            try:
                return float(actual_value) < float(expected_value)
            except (ValueError, TypeError):
                return False
        elif operator == "contains":
            return expected_value in actual_value if isinstance(actual_value, (str, list)) else False
        else:
            logger.warning(f"Unknown operator: {operator}")
            return True

    def get_validation_summary(self, results: Dict[str, ValidationResult]) -> Dict[str, Any]:
        """Get summary of validation results"""
        total_fields = len(results)
        valid_fields = sum(1 for r in results.values() if r.is_valid)
        error_fields = sum(1 for r in results.values() if r.errors)
        warning_fields = sum(1 for r in results.values() if r.warnings)

        return {
            "total_fields": total_fields,
            "valid_fields": valid_fields,
            "error_fields": error_fields,
            "warning_fields": warning_fields,
            "overall_valid": error_fields == 0,
            "error_messages": [msg.message for result in results.values() for msg in result.errors],
            "warning_messages": [msg.message for result in results.values() for msg in result.warnings]
        }

    def add_custom_rule_type(self, rule_type: str, rule_class: Type[ValidationRule]):
        """Add a custom validation rule type"""
        self.rule_types[rule_type] = rule_class
        logger.info(f"Added custom validation rule type: {rule_type}")

    def remove_custom_rule_type(self, rule_type: str):
        """Remove a custom validation rule type"""
        if rule_type in self.rule_types:
            del self.rule_types[rule_type]
            logger.info(f"Removed custom validation rule type: {rule_type}")

    def clear_cache(self):
        """Clear validation cache"""
        self.validation_cache.clear()

    def preload_schema_validation(self, schema: Dict[str, Any]) -> None:
        """Preload validation rules for a schema"""
        rules_dict = self.create_rules_from_schema(schema)
        self.validation_cache.update(rules_dict)
        logger.info(f"Preloaded validation rules for {len(rules_dict)} fields")

    def validate_dataset_quality(self, dataset_path: str, reference_manifest: str = "./docs/quality/reference_manifest.json") -> Dict[str, Any]:
        """Validate dataset quality using the QA suite"""
        try:
            from ....tools.data_quality.benchmark_qa_suite import BenchmarkQASuite

            # Initialize QA suite
            qa_suite = BenchmarkQASuite()

            # Evaluate the dataset
            qa_results = qa_suite.evaluate_dataset(dataset_path, reference_manifest)

            # Format results for GUI
            validation_result = {
                'is_valid': qa_results.overall_pass,
                'quality_tier': qa_results.quality_tier,
                'quality_score': qa_results.summary.get('pass_percentage', 0),
                'total_files': qa_results.summary.get('total_files', 0),
                'metrics': {
                    metric.metric_name: {
                        'score': metric.score,
                        'threshold': metric.threshold,
                        'passed': metric.passed
                    } for metric in qa_results.metrics
                },
                'recommendation': qa_results.summary.get('recommendation', 'unknown'),
                'details': qa_results.summary
            }

            return validation_result

        except ImportError:
            # Fallback if QA suite is not available
            logger.warning("QA Suite not available, returning basic validation")
            return {
                'is_valid': True,
                'quality_tier': 'unknown',
                'quality_score': 0,
                'total_files': 0,
                'metrics': {},
                'recommendation': 'manual_review',
                'details': {'error': 'QA Suite not available'}
            }
        except Exception as e:
            logger.error(f"Dataset quality validation failed: {e}")
            return {
                'is_valid': False,
                'quality_tier': 'unknown',
                'quality_score': 0,
                'total_files': 0,
                'metrics': {},
                'recommendation': 'review_required',
                'details': {'error': str(e)}
            }

    def add_quality_validation_rules(self, field_name: str, quality_threshold: float = 0.9) -> List[ValidationRule]:
        """Add quality-based validation rules for a field"""
        rules = []

        # Add a custom rule to validate quality score if available
        def validate_quality_score(value, context=None):
            if isinstance(value, dict) and 'quality_score' in value:
                if value['quality_score'] < (quality_threshold * 100):
                    return f"Quality score {value['quality_score']:.1f}% is below threshold {quality_threshold * 100}%"
            return None

        rules.append(self.create_rule("custom", validator_func=validate_quality_score))
        return rules