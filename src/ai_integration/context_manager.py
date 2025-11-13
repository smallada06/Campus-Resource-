"""
AI Context Manager for Campus Resource Hub.

This module manages AI context, conversation history, and provides
utilities for building context-aware AI interactions.

Author: AiDD 2025
Date: October 28, 2025
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

from models.user import User
from models.resource import Resource
from models.booking import Booking


logger = logging.getLogger(__name__)


@dataclass
class ContextItem:
    """Represents a single context item for AI processing."""
    type: str
    content: Dict[str, Any]
    timestamp: datetime
    relevance_score: float = 1.0
    source: str = "system"


class AIContextManager:
    """
    Manages context for AI interactions, including user history,
    system state, and conversation context.
    """
    
    def __init__(self, max_context_items: int = 50):
        """
        Initialize the context manager.
        
        Args:
            max_context_items: Maximum number of context items to maintain
        """
        self.max_context_items = max_context_items
        self.context_items: List[ContextItem] = []
    
    def add_context_item(self, item: ContextItem) -> None:
        """
        Add a context item to the manager.
        
        Args:
            item: The context item to add
        """
        self.context_items.append(item)
        
        # Sort by relevance and timestamp
        self.context_items.sort(
            key=lambda x: (x.relevance_score, x.timestamp), 
            reverse=True
        )
        
        # Trim to max items
        if len(self.context_items) > self.max_context_items:
            self.context_items = self.context_items[:self.max_context_items]
    
    def build_user_context(self, user: User) -> Dict[str, Any]:
        """
        Build comprehensive user context for AI interactions.
        
        Args:
            user: The user to build context for
            
        Returns:
            Dictionary containing user context
        """
        # TODO: Implement user context building
        # Should include:
        # - User profile and preferences
        # - Recent booking history
        # - Usage patterns
        # - Preference learning data
        
        context = {
            "user_id": user.user_id,
            "name": user.name,
            "email": user.email,
            "role": user.role.value,
            "department": user.department,
            "created_at": user.created_at.isoformat(),
            "profile": {
                "preferences": self._get_user_preferences(user),
                "booking_history": self._get_booking_history(user),
                "usage_patterns": self._analyze_usage_patterns(user),
                "communication_style": self._analyze_communication_style(user)
            }
        }
        
        return context
    
    def build_resource_context(self, resource: Resource) -> Dict[str, Any]:
        """
        Build resource context for AI interactions.
        
        Args:
            resource: The resource to build context for
            
        Returns:
            Dictionary containing resource context
        """
        # TODO: Implement resource context building
        context = {
            "resource_id": resource.resource_id,
            "title": resource.title,
            "description": resource.description,
            "category": resource.category.value,
            "location": resource.location,
            "capacity": resource.capacity,
            "availability": self._get_resource_availability(resource),
            "usage_stats": self._get_resource_usage_stats(resource),
            "reviews": self._get_resource_reviews(resource)
        }
        
        return context
    
    def build_conversation_context(self, conversation_history: List[Dict]) -> Dict[str, Any]:
        """
        Build conversation context from history.
        
        Args:
            conversation_history: List of conversation turns
            
        Returns:
            Dictionary containing conversation context
        """
        # TODO: Implement conversation context analysis
        context = {
            "turn_count": len(conversation_history),
            "topics": self._extract_topics(conversation_history),
            "intent_progression": self._analyze_intent_progression(conversation_history),
            "unresolved_issues": self._identify_unresolved_issues(conversation_history),
            "user_satisfaction": self._estimate_satisfaction(conversation_history)
        }
        
        return context
    
    def build_system_context(self) -> Dict[str, Any]:
        """
        Build current system context.
        
        Returns:
            Dictionary containing system context
        """
        # TODO: Implement system context building
        context = {
            "timestamp": datetime.utcnow().isoformat(),
            "system_load": self._get_system_load(),
            "active_users": self._get_active_user_count(),
            "resource_availability": self._get_overall_availability(),
            "recent_activities": self._get_recent_activities(),
            "peak_hours": self._get_peak_hours(),
            "maintenance_windows": self._get_maintenance_windows()
        }
        
        return context
    
    def get_relevant_context(self, 
                           query: str, 
                           user: Optional[User] = None,
                           max_items: int = 10) -> List[ContextItem]:
        """
        Get relevant context items for a specific query.
        
        Args:
            query: The query to find relevant context for
            user: Optional user for personalized context
            max_items: Maximum number of items to return
            
        Returns:
            List of relevant context items
        """
        # TODO: Implement context relevance scoring
        # Should use semantic similarity, recency, and user personalization
        
        relevant_items = []
        
        for item in self.context_items:
            relevance = self._calculate_relevance(item, query, user)
            if relevance > 0.3:  # Threshold for relevance
                item.relevance_score = relevance
                relevant_items.append(item)
        
        # Sort by relevance and return top items
        relevant_items.sort(key=lambda x: x.relevance_score, reverse=True)
        return relevant_items[:max_items]
    
    def _get_user_preferences(self, user: User) -> Dict[str, Any]:
        """Extract user preferences from historical data."""
        # TODO: Implement preference extraction
        return {
            "preferred_resources": [],
            "preferred_times": [],
            "preferred_duration": 60,
            "preferred_capacity": 10,
            "communication_preferences": {}
        }
    
    def _get_booking_history(self, user: User) -> List[Dict[str, Any]]:
        """Get user's booking history."""
        # TODO: Implement booking history retrieval
        return []
    
    def _analyze_usage_patterns(self, user: User) -> Dict[str, Any]:
        """Analyze user's usage patterns."""
        # TODO: Implement usage pattern analysis
        return {
            "peak_hours": [],
            "favorite_resources": [],
            "booking_frequency": 0,
            "average_duration": 0
        }
    
    def _analyze_communication_style(self, user: User) -> Dict[str, Any]:
        """Analyze user's communication style from interactions."""
        # TODO: Implement communication style analysis
        return {
            "formality_level": "casual",
            "preferred_response_length": "medium",
            "technical_level": "intermediate"
        }
    
    def _get_resource_availability(self, resource: Resource) -> Dict[str, Any]:
        """Get current resource availability."""
        # TODO: Implement availability checking
        return {
            "current_status": "available",
            "next_booking": None,
            "availability_percentage": 0.8
        }
    
    def _get_resource_usage_stats(self, resource: Resource) -> Dict[str, Any]:
        """Get resource usage statistics."""
        # TODO: Implement usage statistics
        return {
            "total_bookings": 0,
            "average_rating": 0.0,
            "utilization_rate": 0.0,
            "peak_usage_times": []
        }
    
    def _get_resource_reviews(self, resource: Resource) -> List[Dict[str, Any]]:
        """Get resource reviews and ratings."""
        # TODO: Implement review retrieval
        return []
    
    def _extract_topics(self, conversation_history: List[Dict]) -> List[str]:
        """Extract topics from conversation history."""
        # TODO: Implement topic extraction
        return []
    
    def _analyze_intent_progression(self, conversation_history: List[Dict]) -> List[str]:
        """Analyze how user intent has evolved."""
        # TODO: Implement intent progression analysis
        return []
    
    def _identify_unresolved_issues(self, conversation_history: List[Dict]) -> List[str]:
        """Identify unresolved issues from conversation."""
        # TODO: Implement issue identification
        return []
    
    def _estimate_satisfaction(self, conversation_history: List[Dict]) -> float:
        """Estimate user satisfaction from conversation."""
        # TODO: Implement satisfaction estimation
        return 0.8
    
    def _get_system_load(self) -> Dict[str, Any]:
        """Get current system load metrics."""
        # TODO: Implement system load monitoring
        return {
            "cpu_usage": 0.3,
            "memory_usage": 0.4,
            "active_connections": 50
        }
    
    def _get_active_user_count(self) -> int:
        """Get number of currently active users."""
        # TODO: Implement active user counting
        return 0
    
    def _get_overall_availability(self) -> Dict[str, Any]:
        """Get overall resource availability."""
        # TODO: Implement overall availability calculation
        return {
            "total_resources": 0,
            "available_resources": 0,
            "availability_rate": 0.0
        }
    
    def _get_recent_activities(self) -> List[Dict[str, Any]]:
        """Get recent system activities."""
        # TODO: Implement recent activity tracking
        return []
    
    def _get_peak_hours(self) -> List[str]:
        """Get system peak hours."""
        # TODO: Implement peak hour analysis
        return ["09:00-11:00", "14:00-16:00"]
    
    def _get_maintenance_windows(self) -> List[Dict[str, Any]]:
        """Get scheduled maintenance windows."""
        # TODO: Implement maintenance window tracking
        return []
    
    def _calculate_relevance(self, 
                           item: ContextItem, 
                           query: str, 
                           user: Optional[User] = None) -> float:
        """
        Calculate relevance score for a context item.
        
        Args:
            item: Context item to score
            query: Query to score against
            user: Optional user for personalization
            
        Returns:
            Relevance score between 0 and 1
        """
        # TODO: Implement sophisticated relevance scoring
        # Should consider:
        # - Semantic similarity between query and content
        # - Recency of the context item
        # - User personalization factors
        # - Content type importance
        
        base_score = 0.5  # Default relevance
        
        # Recency factor (newer items are more relevant)
        age_hours = (datetime.utcnow() - item.timestamp).total_seconds() / 3600
        recency_factor = max(0.1, 1.0 - (age_hours / 168))  # Decay over a week
        
        # Content type factor
        type_weights = {
            "user_action": 0.8,
            "resource_usage": 0.7,
            "conversation": 0.9,
            "system_event": 0.3
        }
        type_factor = type_weights.get(item.type, 0.5)
        
        # Calculate final score
        relevance = base_score * recency_factor * type_factor
        
        return min(1.0, relevance)
    
    def export_context(self) -> Dict[str, Any]:
        """
        Export current context for debugging or analysis.
        
        Returns:
            Dictionary containing all context data
        """
        return {
            "context_items": [
                {
                    "type": item.type,
                    "content": item.content,
                    "timestamp": item.timestamp.isoformat(),
                    "relevance_score": item.relevance_score,
                    "source": item.source
                }
                for item in self.context_items
            ],
            "item_count": len(self.context_items),
            "export_timestamp": datetime.utcnow().isoformat()
        }
    
    def clear_context(self) -> None:
        """Clear all context items."""
        self.context_items.clear()
        logger.info("AI context cleared")


# Global context manager instance
context_manager = AIContextManager()


def get_context_manager() -> AIContextManager:
    """
    Get the global context manager instance.
    
    Returns:
        The global AIContextManager instance
    """
    return context_manager
