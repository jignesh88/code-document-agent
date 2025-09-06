#!/usr/bin/env python3
"""
Simple Context Extraction Demo
Demonstrates the enhanced context extraction and search capabilities.
"""

import os
import sys

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from enhanced_agents_complete import (
    EnhancedCodeVectorizationAgent,
    ContextSearchAgent,
    AdvancedContextExtractor
)

def demo_basic_context_extraction():
    """Basic demonstration of context extraction"""
    print("🚀 Enhanced Context Extraction Demo")
    print("=" * 50)
    
    # Sample Python code for testing
    sample_code = '''
import requests
import json
from typing import Dict, List, Optional
import logging

class APIClient:
    """Client for interacting with REST APIs"""
    
    def __init__(self, base_url: str, api_key: str):
        """Initialize API client
        
        Args:
            base_url: Base URL for the API
            api_key: Authentication key
        """
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        })
        self.logger = logging.getLogger(__name__)
    
    def get_resource(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """Fetch a resource from the API
        
        Args:
            endpoint: API endpoint path
            params: Optional query parameters
            
        Returns:
            API response data
            
        Raises:
            requests.RequestException: If API request fails
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        try:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            raise
    
    def post_resource(self, endpoint: str, data: Dict) -> Dict:
        """Create a new resource via API
        
        Args:
            endpoint: API endpoint path
            data: Resource data to create
            
        Returns:
            Created resource data
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        try:
            response = self.session.post(url, json=data)
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            self.logger.error(f"API POST failed: {e}")
            raise
    
    def validate_response(self, response: Dict, required_fields: List[str]) -> bool:
        """Validate API response contains required fields
        
        Args:
            response: API response to validate
            required_fields: List of required field names
            
        Returns:
            True if response is valid
        """
        return all(field in response for field in required_fields)

def create_api_client(base_url: str, api_key: str) -> APIClient:
    """Factory function for creating API clients
    
    Args:
        base_url: API base URL
        api_key: Authentication key
        
    Returns:
        Configured APIClient instance
    """
    return APIClient(base_url, api_key)

# Usage example
if __name__ == "__main__":
    client = create_api_client("https://api.example.com", "your-api-key")
    
    try:
        users = client.get_resource("users", {"limit": 10})
        print(f"Found {len(users)} users")
        
        new_user = client.post_resource("users", {
            "name": "John Doe",
            "email": "john@example.com"
        })
        print(f"Created user: {new_user['id']}")
        
    except Exception as e:
        print(f"Error: {e}")
'''
    
    # Initialize context extractor
    print("\\n🔍 Initializing Advanced Context Extractor...")
    extractor = AdvancedContextExtractor()
    
    # Extract context from sample code
    print("\\n📊 Extracting Context from Sample Code...")
    context = extractor.extract_file_context('api_client.py', sample_code, 'python')
    
    # Display comprehensive results
    print("\\n📄 File Analysis Results:")
    print("-" * 30)
    print(f"File: {context.path}")
    print(f"Language: {context.language}")
    print(f"Purpose: {context.purpose_summary}")
    print(f"Lines of Code: {context.lines_of_code}")
    print(f"Complexity Score: {context.complexity_score}")
    print(f"Context Tags: {', '.join(context.context_tags)}")
    
    # Function analysis
    print(f"\\n🔧 Functions Found: {len(context.functions)}")
    for i, func in enumerate(context.functions, 1):
        print(f"{i}. {func.name}:")
        print(f"   • Purpose: {func.docstring.split('.')[0] if func.docstring else 'No description'}")
        print(f"   • Parameters: {len(func.parameters)}")
        print(f"   • Complexity: {func.complexity_score}")
        print(f"   • Lines: {func.line_start}-{func.line_end}")
    
    # Class analysis  
    print(f"\\n🏗️ Classes Found: {len(context.classes)}")
    for i, cls in enumerate(context.classes, 1):
        print(f"{i}. {cls.name}:")
        print(f"   • Purpose: {cls.docstring.split('.')[0] if cls.docstring else 'No description'}")
        print(f"   • Methods: {len(cls.methods)}")
        print(f"   • Inheritance: {', '.join(cls.inheritance) if cls.inheritance else 'None'}")
        print(f"   • Lines: {cls.line_start}-{cls.line_end}")
    
    # Import analysis
    print(f"\\n📦 Imports Found: {len(context.imports)}")
    for imp in context.imports:
        print(f"   • {imp}")
    
    return context

def demo_agent_capabilities():
    """Demonstrate enhanced agent capabilities"""
    print("\\n\\n🤖 Enhanced Agent Capabilities")
    print("=" * 50)
    
    # Initialize agents
    print("\\n⚡ Initializing Enhanced Agents...")
    try:
        vectorization_agent = EnhancedCodeVectorizationAgent()
        context_search_agent = ContextSearchAgent()
        
        print("✅ Enhanced Vectorization Agent ready")
        print("✅ Context Search Agent ready")
        
        # Show agent descriptions
        print("\\n📋 Agent Descriptions:")
        print(f"\\n1. Enhanced Vectorization Agent:")
        print(f"   {vectorization_agent.description}")
        
        print(f"\\n2. Context Search Agent:")
        print(f"   {context_search_agent.description}")
        
        return vectorization_agent, context_search_agent
        
    except Exception as e:
        print(f"❌ Error initializing agents: {e}")
        return None, None

def demo_search_scenarios():
    """Demonstrate different search scenarios"""
    print("\\n\\n🔍 Context Search Scenarios")
    print("=" * 50)
    
    search_scenarios = [
        {
            "query": "How do I make API requests?",
            "context_type": "function",
            "description": "Should find API request functions with high relevance"
        },
        {
            "query": "Show me the API client class",
            "context_type": "class",
            "description": "Should find APIClient class with full context"
        },
        {
            "query": "Find error handling code",
            "context_type": None,
            "description": "Should find exception handling across functions"
        },
        {
            "query": "What validation functions are available?",
            "context_type": "function",
            "description": "Should find validation-related functions"
        }
    ]
    
    print("\\n📝 Example Search Scenarios:")
    for i, scenario in enumerate(search_scenarios, 1):
        print(f"\\n{i}. Query: '{scenario['query']}'")
        print(f"   Context Filter: {scenario['context_type'] or 'All'}")
        print(f"   Expected Result: {scenario['description']}")
    
    return search_scenarios

def show_feature_comparison():
    """Show comparison between standard and enhanced features"""
    print("\\n\\n📊 Feature Comparison: Standard vs Enhanced")
    print("=" * 60)
    
    features = {
        "Context Extraction": {
            "Standard": "Basic file content indexing",
            "Enhanced": "AST-based function/class/file level extraction"
        },
        "Search Granularity": {
            "Standard": "File-level search only",
            "Enhanced": "Function, class, and file-level search"
        },
        "Metadata": {
            "Standard": "Basic file metadata",
            "Enhanced": "Rich context: complexity, parameters, dependencies"
        },
        "Search Ranking": {
            "Standard": "Vector similarity only",
            "Enhanced": "Context-aware ranking with multiple factors"
        },
        "Code Understanding": {
            "Standard": "Text-based analysis",
            "Enhanced": "Semantic code structure analysis"
        },
        "Search Filtering": {
            "Standard": "Basic language/file filtering",
            "Enhanced": "Context type filtering (file/function/class)"
        }
    }
    
    print("\\n🔄 Comparison Table:")
    print("-" * 60)
    print(f"{'Feature':<20} {'Standard':<25} {'Enhanced'}")
    print("-" * 60)
    
    for feature, comparison in features.items():
        print(f"{feature:<20} {comparison['Standard'][:24]:<25} {comparison['Enhanced']}")
    
def main():
    """Main demonstration function"""
    print("🌟 Enhanced LangChain Agentic System Demo")
    print("   Advanced Context Extraction & Search")
    print("=" * 60)
    
    try:
        # Run basic context extraction demo
        context = demo_basic_context_extraction()
        
        # Demonstrate agent capabilities
        vectorization_agent, context_search_agent = demo_agent_capabilities()
        
        # Show search scenarios
        search_scenarios = demo_search_scenarios()
        
        # Feature comparison
        show_feature_comparison()
        
        print("\\n\\n🎉 Demo Complete!")
        print("=" * 40)
        
        # Summary statistics
        if context:
            print("\\n📈 Demo Statistics:")
            print(f"  • Functions analyzed: {len(context.functions)}")
            print(f"  • Classes analyzed: {len(context.classes)}")
            print(f"  • Imports found: {len(context.imports)}")
            print(f"  • Context tags generated: {len(context.context_tags)}")
            print(f"  • Code complexity score: {context.complexity_score}")
        
        print("\\n🚀 Enhanced Features Ready!")
        print("\\nKey Improvements:")
        print("  ✅ AST-based code understanding")
        print("  ✅ Function and class-level search")
        print("  ✅ Rich context metadata")
        print("  ✅ Intelligent search ranking")
        print("  ✅ Context-aware filtering")
        
        print("\\n📝 Next Steps:")
        print("  1. Update your notebook with enhanced agents")
        print("  2. Test with your own code repositories")
        print("  3. Experiment with context-specific searches")
        print("  4. Integrate with your existing workflows")
        
    except Exception as e:
        print(f"\\n❌ Demo Error: {e}")
        print("Please check that all dependencies are properly installed")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()