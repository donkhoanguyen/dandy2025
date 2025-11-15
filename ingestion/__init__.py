"""
Ingestion workflow: Ingestion Agent → Memory Agent
Processes user input (text/images) and stores in Knowledge Graph
"""

try:
    from .graph import create_ingestion_graph
    __all__ = ["create_ingestion_graph"]
except ImportError:
    # LangGraph not available or has issues - that's okay for standalone image processing
    __all__ = []

