# AI Integration Documentation

## Overview

The Campus Resource Hub features comprehensive AI integration using the Model Context Protocol (MCP) to provide intelligent, context-aware functionality that enhances the user experience and optimizes resource management.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [MCP Server Setup](#mcp-server-setup)
3. [AI Services](#ai-services)
4. [Configuration](#configuration)
5. [Usage Examples](#usage-examples)
6. [API Reference](#api-reference)
7. [Development Guide](#development-guide)
8. [Troubleshooting](#troubleshooting)

## Architecture Overview

### Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Flask Web Application                    │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   Web UI    │  │  REST API   │  │  Background Tasks   │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                   AI Integration Layer                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │ AI Services │  │ MCP Client  │  │   Context Manager   │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                    MCP Server Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │ LLM Gateway │  │ Tool Router │  │  Resource Context   │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                   External AI Services                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐ │
│  │   OpenAI    │  │  Anthropic  │  │  Custom Models      │ │
│  └─────────────┘  └─────────────┘  └─────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **User Request** → Web Interface or API
2. **Context Collection** → AI Services gather relevant data
3. **MCP Communication** → Format request for MCP server
4. **AI Processing** → External AI services process request
5. **Response Formatting** → Convert AI response to user-friendly format
6. **Action Execution** → Perform any required actions
7. **User Response** → Return results to user

## MCP Server Setup

### Installation

1. **Install MCP Dependencies**
   ```bash
   pip install mcp openai anthropic
   ```

2. **Configure Environment**
   ```bash
   export OPENAI_API_KEY="your-openai-key"
   export ANTHROPIC_API_KEY="your-anthropic-key"
   export MCP_SERVER_PORT=8080
   ```

3. **Start MCP Server**
   ```bash
   cd src/ai_integration
   python mcp_server.py
   ```

### MCP Server Configuration

```python
# ai_integration/mcp_server.py configuration
MCP_CONFIG = {
    "server": {
        "name": "campus-resource-hub",
        "version": "1.0.0",
        "port": 8080,
        "host": "localhost"
    },
    "capabilities": {
        "resources": True,
        "tools": True,
        "prompts": True,
        "logging": True
    },
    "ai_providers": {
        "openai": {
            "model": "gpt-4",
            "max_tokens": 1000,
            "temperature": 0.7
        },
        "anthropic": {
            "model": "claude-3-sonnet-20240229",
            "max_tokens": 1000,
            "temperature": 0.7
        }
    }
}
```

## AI Services

### 1. Smart Resource Recommendations

**Purpose**: Provide personalized resource recommendations based on user behavior, preferences, and current needs.

**Implementation**:
```python
class RecommendationService:
    def get_recommendations(self, user_id, context=None):
        # Collect user history
        user_bookings = get_user_booking_history(user_id)
        user_preferences = get_user_preferences(user_id)
        
        # Build context for AI
        context_data = {
            "user_history": user_bookings,
            "preferences": user_preferences,
            "current_context": context,
            "available_resources": get_available_resources()
        }
        
        # Send to MCP server
        response = mcp_client.call_tool("recommend_resources", context_data)
        
        return format_recommendations(response)
```

**Features**:
- Historical booking analysis
- Preference learning
- Contextual awareness (time, location, purpose)
- Real-time availability integration
- Collaborative filtering

### 2. Natural Language Search

**Purpose**: Enable users to search for resources using natural language queries.

**Implementation**:
```python
class NLSearchService:
    def search_resources(self, query, filters=None):
        # Preprocess query
        processed_query = self.preprocess_query(query)
        
        # Build search context
        search_context = {
            "query": processed_query,
            "filters": filters or {},
            "available_resources": get_all_resources(),
            "search_history": get_search_patterns()
        }
        
        # Call AI service
        response = mcp_client.call_tool("natural_search", search_context)
        
        return self.format_search_results(response)
    
    def preprocess_query(self, query):
        return {
            "original": query,
            "tokens": tokenize(query),
            "intent": detect_intent(query),
            "entities": extract_entities(query)
        }
```

**Features**:
- Intent recognition
- Entity extraction
- Semantic search
- Query expansion
- Result ranking

### 3. Automated Scheduling Assistant

**Purpose**: Help users find optimal booking times and resolve scheduling conflicts.

**Implementation**:
```python
class SchedulingAssistant:
    def suggest_optimal_times(self, resource_id, requirements):
        # Analyze resource availability
        availability = get_resource_availability(resource_id)
        
        # Collect scheduling context
        context = {
            "resource": get_resource_details(resource_id),
            "requirements": requirements,
            "availability": availability,
            "user_patterns": get_user_scheduling_patterns(),
            "peak_times": get_usage_analytics()
        }
        
        # Get AI suggestions
        response = mcp_client.call_tool("optimize_scheduling", context)
        
        return format_time_suggestions(response)
    
    def resolve_conflicts(self, conflicting_bookings):
        # Implementation for conflict resolution
        pass
```

**Features**:
- Optimal time slot identification
- Conflict detection and resolution
- Usage pattern analysis
- Multi-constraint optimization
- Alternative suggestions

### 4. Predictive Analytics

**Purpose**: Forecast resource demand and usage patterns to improve planning.

**Implementation**:
```python
class PredictiveAnalytics:
    def forecast_demand(self, resource_id, time_period):
        # Collect historical data
        historical_data = get_historical_usage(resource_id, time_period)
        
        # Build prediction context
        context = {
            "historical_usage": historical_data,
            "seasonal_patterns": get_seasonal_patterns(),
            "external_factors": get_external_factors(),
            "resource_characteristics": get_resource_details(resource_id)
        }
        
        # Generate predictions
        response = mcp_client.call_tool("predict_demand", context)
        
        return format_predictions(response)
```

**Features**:
- Demand forecasting
- Seasonal pattern recognition
- Anomaly detection
- Capacity planning
- Resource optimization

### 5. Intelligent Chat Assistant

**Purpose**: Provide conversational AI interface for user support and guidance.

**Implementation**:
```python
class ChatAssistant:
    def process_message(self, user_id, message, conversation_history):
        # Build conversation context
        context = {
            "user": get_user_details(user_id),
            "message": message,
            "history": conversation_history,
            "system_state": get_system_state(),
            "available_actions": get_available_actions(user_id)
        }
        
        # Process with AI
        response = mcp_client.call_tool("chat_assist", context)
        
        return format_chat_response(response)
```

**Features**:
- Natural conversation flow
- Context awareness
- Action suggestions
- Multi-turn dialogue
- Personalized responses

## Configuration

### Environment Variables

```bash
# AI Service Configuration
OPENAI_API_KEY=your_openai_api_key
ANTHROPIC_API_KEY=your_anthropic_api_key
MCP_SERVER_URL=http://localhost:8080
MCP_SERVER_TIMEOUT=30

# Feature Flags
ENABLE_AI_RECOMMENDATIONS=true
ENABLE_NL_SEARCH=true
ENABLE_SCHEDULING_ASSISTANT=true
ENABLE_PREDICTIVE_ANALYTICS=true
ENABLE_CHAT_ASSISTANT=true

# Performance Settings
AI_CACHE_TTL=300
AI_MAX_CONCURRENT_REQUESTS=10
AI_REQUEST_TIMEOUT=15

# Model Configuration
DEFAULT_AI_PROVIDER=openai
RECOMMENDATION_MODEL=gpt-4
SEARCH_MODEL=gpt-3.5-turbo
CHAT_MODEL=claude-3-sonnet
ANALYTICS_MODEL=gpt-4
```

### Flask Configuration

```python
# config.py additions
class Config:
    # AI Configuration
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY')
    MCP_SERVER_URL = os.environ.get('MCP_SERVER_URL', 'http://localhost:8080')
    
    # AI Feature Flags
    ENABLE_AI_FEATURES = os.environ.get('ENABLE_AI_FEATURES', 'true').lower() == 'true'
    
    # AI Performance Settings
    AI_CACHE_TTL = int(os.environ.get('AI_CACHE_TTL', 300))
    AI_MAX_CONCURRENT_REQUESTS = int(os.environ.get('AI_MAX_CONCURRENT_REQUESTS', 10))
```

## Usage Examples

### 1. Getting Resource Recommendations

```python
from ai_integration.ai_services import RecommendationService

# Initialize service
recommender = RecommendationService()

# Get recommendations for a user
recommendations = recommender.get_recommendations(
    user_id=123,
    context={
        "purpose": "team meeting",
        "duration": 120,  # minutes
        "attendees": 8,
        "required_equipment": ["projector", "whiteboard"]
    }
)

print(recommendations)
# Output:
# {
#     "recommendations": [
#         {
#             "resource_id": 456,
#             "title": "Conference Room B",
#             "confidence": 0.92,
#             "reasons": ["Perfect size for 8 people", "Has projector", "Available at preferred time"],
#             "available_slots": ["2024-01-15T14:00:00", "2024-01-15T16:00:00"]
#         }
#     ],
#     "explanation": "Based on your previous bookings and requirements..."
# }
```

### 2. Natural Language Search

```javascript
// Frontend JavaScript example
async function searchWithNL(query) {
    const response = await fetch('/ai/api/search', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({ query: query })
    });
    
    const results = await response.json();
    displaySearchResults(results);
}

// Usage
searchWithNL("I need a quiet room for 4 people with a computer for the morning");
```

### 3. Chat Assistant Integration

```python
# In your Flask route
@ai_bp.route('/api/chat', methods=['POST'])
@login_required
def chat():
    data = request.get_json()
    message = data.get('message')
    
    # Get conversation history
    history = get_user_conversation_history(current_user.id)
    
    # Process with AI
    response = chat_assistant.process_message(
        user_id=current_user.id,
        message=message,
        conversation_history=history
    )
    
    # Save to history
    save_conversation_turn(current_user.id, message, response)
    
    return jsonify(response)
```

### 4. Scheduling Assistant

```python
# Get optimal booking times
optimal_times = scheduling_assistant.suggest_optimal_times(
    resource_id=789,
    requirements={
        "duration": 90,  # minutes
        "preferred_times": ["morning", "afternoon"],
        "avoid_conflicts_with": ["lunch_time"],
        "priority": "high"
    }
)

print(optimal_times)
# Output:
# {
#     "suggestions": [
#         {
#             "start_time": "2024-01-15T09:00:00",
#             "end_time": "2024-01-15T10:30:00",
#             "confidence": 0.95,
#             "reasoning": "Low demand period, perfect duration match"
#         }
#     ],
#     "alternatives": [...],
#     "insights": "This resource is typically less busy in the morning..."
# }
```

## API Reference

### REST Endpoints

#### Chat Assistant
```
POST /ai/api/chat
Content-Type: application/json

{
    "message": "I need help finding a study room",
    "context": {
        "purpose": "group study",
        "duration": 120
    }
}

Response:
{
    "message": "I can help you find a study room. Based on your needs...",
    "suggestions": [...],
    "actions": [...]
}
```

#### Resource Recommendations
```
GET /ai/api/recommendations?user_id=123&context=study
Response:
{
    "recommendations": [...],
    "explanation": "...",
    "confidence": 0.87
}
```

#### Natural Language Search
```
POST /ai/api/search
{
    "query": "quiet room for programming with multiple monitors"
}

Response:
{
    "results": [...],
    "interpreted_query": {...},
    "suggestions": [...]
}
```

#### Predictive Analytics
```
GET /ai/api/analytics/forecast?resource_id=456&period=7d
Response:
{
    "forecast": [...],
    "confidence_intervals": [...],
    "insights": [...]
}
```

### MCP Tool Definitions

#### recommend_resources
```json
{
    "name": "recommend_resources",
    "description": "Generate resource recommendations based on user context",
    "inputSchema": {
        "type": "object",
        "properties": {
            "user_history": {"type": "array"},
            "preferences": {"type": "object"},
            "current_context": {"type": "object"},
            "available_resources": {"type": "array"}
        }
    }
}
```

#### natural_search
```json
{
    "name": "natural_search",
    "description": "Process natural language search queries",
    "inputSchema": {
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "filters": {"type": "object"},
            "available_resources": {"type": "array"}
        }
    }
}
```

## Development Guide

### Adding New AI Features

1. **Define the Service**
   ```python
   # ai_integration/ai_services.py
   class NewAIService:
       def __init__(self, mcp_client):
           self.mcp_client = mcp_client
       
       def new_ai_function(self, input_data):
           # Process input
           context = self.build_context(input_data)
           
           # Call MCP tool
           response = self.mcp_client.call_tool("new_tool", context)
           
           # Format response
           return self.format_response(response)
   ```

2. **Add MCP Tool**
   ```python
   # ai_integration/mcp_server.py
   @server.tool("new_tool")
   def new_tool(input_data):
       # Tool implementation
       return process_with_ai(input_data)
   ```

3. **Create API Endpoint**
   ```python
   # controllers/ai.py
   @ai_bp.route('/api/new-feature', methods=['POST'])
   @login_required
   def new_feature():
       # Handle request
       result = new_ai_service.new_ai_function(request.get_json())
       return jsonify(result)
   ```

4. **Add Frontend Integration**
   ```javascript
   // static/js/ai-features.js
   function useNewAIFeature(data) {
       return fetch('/ai/api/new-feature', {
           method: 'POST',
           headers: {'Content-Type': 'application/json'},
           body: JSON.stringify(data)
       }).then(response => response.json());
   }
   ```

### Testing AI Features

```python
# tests/test_ai_integration.py
class TestAIIntegration:
    def test_recommendations(self, client, mock_mcp):
        # Mock MCP response
        mock_mcp.call_tool.return_value = {
            "recommendations": [{"resource_id": 1, "confidence": 0.9}]
        }
        
        # Test the service
        service = RecommendationService(mock_mcp)
        result = service.get_recommendations(user_id=1)
        
        assert len(result["recommendations"]) == 1
        assert result["recommendations"][0]["confidence"] == 0.9
```

## Troubleshooting

### Common Issues

1. **MCP Server Connection Failed**
   ```
   Error: Connection refused to MCP server
   Solution: Ensure MCP server is running on correct port
   Check: curl http://localhost:8080/health
   ```

2. **AI API Rate Limits**
   ```
   Error: Rate limit exceeded
   Solution: Implement request queuing and retry logic
   Check: AI service usage dashboard
   ```

3. **Context Size Exceeded**
   ```
   Error: Token limit exceeded
   Solution: Implement context truncation and summarization
   Check: Input data size before sending to AI
   ```

### Debugging

1. **Enable Debug Logging**
   ```python
   import logging
   logging.getLogger('ai_integration').setLevel(logging.DEBUG)
   ```

2. **Monitor MCP Communication**
   ```python
   # Add to ai_services.py
   def debug_mcp_call(self, tool_name, context):
       logger.debug(f"MCP Call: {tool_name}")
       logger.debug(f"Context: {json.dumps(context, indent=2)}")
       
       response = self.mcp_client.call_tool(tool_name, context)
       
       logger.debug(f"Response: {json.dumps(response, indent=2)}")
       return response
   ```

3. **Performance Monitoring**
   ```python
   import time
   
   def timed_ai_call(func):
       def wrapper(*args, **kwargs):
           start = time.time()
           result = func(*args, **kwargs)
           duration = time.time() - start
           logger.info(f"AI call took {duration:.2f} seconds")
           return result
       return wrapper
   ```

### Performance Optimization

1. **Caching Strategy**
   ```python
   from functools import lru_cache
   
   @lru_cache(maxsize=100)
   def cached_recommendations(user_id, context_hash):
       return get_recommendations(user_id, context_hash)
   ```

2. **Async Processing**
   ```python
   import asyncio
   
   async def async_ai_call(tool_name, context):
       return await mcp_client.async_call_tool(tool_name, context)
   ```

3. **Request Batching**
   ```python
   class BatchProcessor:
       def __init__(self, batch_size=10):
           self.batch_size = batch_size
           self.pending_requests = []
       
       def add_request(self, request):
           self.pending_requests.append(request)
           if len(self.pending_requests) >= self.batch_size:
               return self.process_batch()
       
       def process_batch(self):
           # Process multiple requests together
           pass
   ```

## Security Considerations

1. **API Key Protection**
   - Store keys in environment variables
   - Use key rotation policies
   - Monitor usage patterns

2. **Input Validation**
   - Sanitize all user inputs
   - Validate data types and ranges
   - Prevent injection attacks

3. **Rate Limiting**
   - Implement per-user rate limits
   - Monitor AI service costs
   - Set usage quotas

4. **Data Privacy**
   - Anonymize sensitive data
   - Implement data retention policies
   - Ensure GDPR compliance

---

For more information, contact the development team or check the [main documentation](../README.md).
