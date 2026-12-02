"""Executable Expert System components for AI-004."""

from .config_loader import (
    ExpertSystemConfig,
    load_expert_system_from_dict,
    load_expert_system_json,
)
from .conflict_resolution import SUPPORTED_STRATEGIES, select_rule
from .explanation import ExplanationFacility, FiringRecord
from .inference_engine import BackwardResult, ExpertSystemEngine, ForwardResult
from .rule_model import Condition, ProductionRule
from .validator import ValidationReport, validate_rule_base
from .working_memory import Fact, WorkingMemory

__all__ = [
    "BackwardResult",
    "Condition",
    "ExpertSystemConfig",
    "ExpertSystemEngine",
    "ExplanationFacility",
    "Fact",
    "FiringRecord",
    "ForwardResult",
    "ProductionRule",
    "SUPPORTED_STRATEGIES",
    "ValidationReport",
    "WorkingMemory",
    "load_expert_system_from_dict",
    "load_expert_system_json",
    "select_rule",
    "validate_rule_base",
]
