"""
Aclarador - Language Clarity Analyzer
Multi-agent system for analyzing and improving text clarity
"""

__version__ = "1.0.0"

# Make AgentCoordinator easily importable
try:
    from .agent_coordinator import AgentCoordinator
    __all__ = ['AgentCoordinator']
except ImportError as e:
    # If dependencies not installed, provide helpful error
    import warnings
    warnings.warn(f"Could not import AgentCoordinator: {e}")
    __all__ = []
