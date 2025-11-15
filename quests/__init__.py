"""
Quest generation workflow: Relationship Analyst → Quest Generator → Message Coach
Generates social quests for the next 7-14 days
"""

from .graph import create_quest_graph

__all__ = ["create_quest_graph"]

