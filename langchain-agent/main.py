"""Main entry point for the Code Agent application."""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.utils.logging import configure_logging
from src.agents.code_agent import CodeAgent
import structlog

# Load environment variables
load_dotenv()

# Configure logging
configure_logging()
logger = structlog.get_logger(__name__)


async def main():
    """Main function demonstrating Code Agent usage."""
    try:
        logger.info("Starting Code Agent demo")
        
        # Create agent instance
        session_id = "demo_session_001"
        agent = CodeAgent(session_id=session_id, user_id="demo_user")
        
        print("🤖 Code Agent Demo")
        print("=" * 50)
        print("Type 'quit' to exit, 'status' for agent status, 'clear' to clear context")
        print()
        
        while True:
            try:
                # Get user input
                user_input = input("You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye! 👋")
                    break
                
                if user_input.lower() == 'status':
                    status = agent.get_status()
                    print(f"Agent Status: {status}")
                    continue
                
                if user_input.lower() == 'clear':
                    agent.clear_context()
                    print("Context cleared! 🧹")
                    continue
                
                if user_input.lower() == 'help':
                    print_help()
                    continue
                
                if not user_input:
                    continue
                
                # Process with agent
                print("🤖 Agent:", end=" ")
                response = agent.chat(user_input)
                print(response)
                print()
                
            except KeyboardInterrupt:
                print("\nGoodbye! 👋")
                break
            except Exception as e:
                logger.error("Error in main loop", error=str(e))
                print(f"❌ Error: {e}")
                print()
    
    except Exception as e:
        logger.error("Failed to start Code Agent", error=str(e))
        print(f"❌ Failed to start Code Agent: {e}")
        sys.exit(1)


def print_help():
    """Print help information."""
    help_text = """
🤖 Code Agent Help

Available Commands:
  quit/exit/q  - Exit the application
  status       - Show agent status
  clear        - Clear conversation context
  help         - Show this help message

Sample Questions to Try:
  • "Analyze this Python code: def hello(): print('world')"
  • "Generate a function that calculates fibonacci numbers"
  • "Search for similar code patterns about sorting"
  • "What can you help me with?"

The agent can:
  ✓ Analyze code quality and structure
  ✓ Generate code based on requirements
  ✓ Search for similar code patterns
  ✓ Maintain conversation context
  ✓ Track project information
"""
    print(help_text)


async def demo_project_analysis():
    """Demonstrate project analysis functionality."""
    logger.info("Starting project analysis demo")
    
    # Create agent
    session_id = "project_analysis_demo"
    agent = CodeAgent(session_id=session_id, user_id="demo_user")
    
    # Sample project files
    project_files = [
        {
            "path": "src/main.py",
            "content": '''
def main():
    """Main entry point."""
    print("Hello, World!")
    
if __name__ == "__main__":
    main()
            ''',
            "language": "python"
        },
        {
            "path": "src/utils.py",
            "content": '''
def fibonacci(n):
    """Calculate fibonacci number."""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def factorial(n):
    """Calculate factorial."""
    if n <= 1:
        return 1
    return n * factorial(n-1)
            ''',
            "language": "python"
        },
        {
            "path": "tests/test_utils.py",
            "content": '''
import unittest
from src.utils import fibonacci, factorial

class TestUtils(unittest.TestCase):
    def test_fibonacci(self):
        self.assertEqual(fibonacci(0), 0)
        self.assertEqual(fibonacci(1), 1)
        self.assertEqual(fibonacci(5), 5)
    
    def test_factorial(self):
        self.assertEqual(factorial(0), 1)
        self.assertEqual(factorial(5), 120)
            ''',
            "language": "python"
        }
    ]
    
    project_info = {
        "name": "Sample Project",
        "language": "python",
        "framework": "none",
        "description": "A sample project for demonstration"
    }
    
    try:
        # Analyze project
        print("🔍 Analyzing project...")
        results = await agent.analyze_project(project_files, project_info)
        
        print("📊 Project Analysis Results:")
        print(f"  • Status: {results['status']}")
        print(f"  • Files analyzed: {results['total_tasks']}")
        print(f"  • Completed tasks: {results['completed_tasks']}")
        print(f"  • Execution time: {results['duration']:.2f} seconds")
        
        # Ask questions about the analyzed project
        questions = [
            "What functions are in this project?",
            "Are there any performance issues?",
            "What tests are available?",
            "Search for recursive functions"
        ]
        
        for question in questions:
            print(f"\n🤔 Question: {question}")
            response = agent.chat(question)
            print(f"🤖 Answer: {response}")
        
    except Exception as e:
        logger.error("Project analysis demo failed", error=str(e))
        print(f"❌ Project analysis failed: {e}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Code Agent Demo")
    parser.add_argument(
        "--demo", 
        choices=["chat", "project"], 
        default="chat",
        help="Demo type to run"
    )
    args = parser.parse_args()
    
    if args.demo == "chat":
        asyncio.run(main())
    elif args.demo == "project":
        asyncio.run(demo_project_analysis())