"""Basic usage examples for the Code Agent."""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'src'))

from src.agents.code_agent import CodeAgent
from src.utils.logging import configure_logging
import structlog

load_dotenv()
configure_logging()
logger = structlog.get_logger(__name__)


async def basic_chat_example():
    """Basic chat interaction example."""
    print("🔵 Basic Chat Example")
    print("-" * 30)
    
    # Create agent
    agent = CodeAgent("basic_chat_session")
    
    # List of example interactions
    interactions = [
        "Hello! What can you help me with?",
        "Analyze this Python code: def add(a, b): return a + b",
        "Generate a Python function that sorts a list of numbers",
        "Search for similar code about addition functions"
    ]
    
    for message in interactions:
        print(f"\n👤 User: {message}")
        response = agent.chat(message)
        print(f"🤖 Agent: {response}")
    
    print("\n✅ Basic chat example completed")


async def code_analysis_example():
    """Code analysis example."""
    print("\n🟢 Code Analysis Example")
    print("-" * 30)
    
    agent = CodeAgent("code_analysis_session")
    
    sample_code = '''
def fibonacci(n):
    """Calculate fibonacci number recursively."""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

def fibonacci_iterative(n):
    """Calculate fibonacci number iteratively."""
    if n <= 1:
        return n
    
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b

# Example usage
print(fibonacci(10))
print(fibonacci_iterative(10))
'''
    
    message = f"Analyze this Python code and provide insights about performance and best practices:\n\n{sample_code}"
    print(f"👤 User: Analyzing fibonacci implementation...")
    
    response = agent.chat(message)
    print(f"🤖 Agent: {response}")
    
    print("\n✅ Code analysis example completed")


async def code_generation_example():
    """Code generation example."""
    print("\n🟡 Code Generation Example")
    print("-" * 30)
    
    agent = CodeAgent("code_generation_session")
    
    requirements = [
        "Generate a Python class for managing a shopping cart with add, remove, and total methods",
        "Create a JavaScript function that validates email addresses using regex",
        "Generate a Python function that reads a CSV file and returns a list of dictionaries"
    ]
    
    for requirement in requirements:
        print(f"\n👤 User: {requirement}")
        response = agent.chat(requirement)
        print(f"🤖 Agent: {response}")
    
    print("\n✅ Code generation example completed")


async def project_analysis_example():
    """Project analysis example."""
    print("\n🟣 Project Analysis Example")
    print("-" * 30)
    
    agent = CodeAgent("project_session")
    
    # Sample project files
    project_files = [
        {
            "path": "app.py",
            "content": '''
from flask import Flask, request, jsonify
from datetime import datetime
import sqlite3

app = Flask(__name__)

@app.route('/api/users', methods=['GET'])
def get_users():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    conn.close()
    return jsonify(users)

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO users (name, email, created_at) VALUES (?, ?, ?)',
        (data['name'], data['email'], datetime.now())
    )
    conn.commit()
    conn.close()
    return jsonify({'message': 'User created'}), 201

if __name__ == '__main__':
    app.run(debug=True)
            ''',
            "language": "python"
        },
        {
            "path": "models.py",
            "content": '''
import sqlite3
from datetime import datetime

class User:
    def __init__(self, id=None, name=None, email=None, created_at=None):
        self.id = id
        self.name = name
        self.email = email
        self.created_at = created_at or datetime.now()
    
    def save(self):
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        if self.id:
            cursor.execute(
                'UPDATE users SET name=?, email=? WHERE id=?',
                (self.name, self.email, self.id)
            )
        else:
            cursor.execute(
                'INSERT INTO users (name, email, created_at) VALUES (?, ?, ?)',
                (self.name, self.email, self.created_at)
            )
        conn.commit()
        conn.close()
    
    @classmethod
    def get_all(cls):
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users')
        users = [cls(*row) for row in cursor.fetchall()]
        conn.close()
        return users
            ''',
            "language": "python"
        }
    ]
    
    project_info = {
        "name": "Flask User API",
        "language": "python",
        "framework": "flask",
        "description": "Simple REST API for user management"
    }
    
    # Analyze the project
    print("🔍 Analyzing Flask project...")
    results = await agent.analyze_project(project_files, project_info)
    
    print(f"📊 Analysis completed in {results['duration']:.2f} seconds")
    print(f"Files processed: {results['completed_tasks']}/{results['total_tasks']}")
    
    # Ask questions about the project
    questions = [
        "What are the main components of this Flask application?",
        "Are there any security issues I should be aware of?",
        "How can I improve the database handling?",
        "What tests should I write for this application?"
    ]
    
    for question in questions:
        print(f"\n👤 User: {question}")
        response = agent.chat(question)
        print(f"🤖 Agent: {response}")
    
    print("\n✅ Project analysis example completed")


async def context_management_example():
    """Context management example."""
    print("\n🟠 Context Management Example")
    print("-" * 30)
    
    agent = CodeAgent("context_session", user_id="example_user")
    
    # Build up context over multiple interactions
    conversations = [
        "I'm working on a Python web application using FastAPI",
        "I need help with user authentication",
        "What's the best way to store user passwords?",
        "Can you generate a User model with password hashing?",
        "Now I need a login endpoint that validates credentials",
        "What about JWT token generation for authenticated users?"
    ]
    
    for i, message in enumerate(conversations, 1):
        print(f"\n[{i}] 👤 User: {message}")
        response = agent.chat(message)
        print(f"[{i}] 🤖 Agent: {response}")
    
    # Show conversation history
    print("\n📚 Conversation History:")
    history = agent.get_conversation_history()
    for i, msg in enumerate(history[-4:], 1):  # Show last 4 messages
        role = "👤" if msg["role"] == "user" else "🤖"
        print(f"  [{i}] {role} {msg['role'].title()}: {msg['content'][:100]}...")
    
    print("\n✅ Context management example completed")


async def error_handling_example():
    """Error handling example."""
    print("\n🔴 Error Handling Example")
    print("-" * 30)
    
    agent = CodeAgent("error_session")
    
    # Test various error scenarios
    test_cases = [
        "Analyze this invalid code: def broken( syntax error",
        "Generate code for an impossible requirement: create a function that divides by zero safely",
        "",  # Empty message
        "Search for code that doesn't exist in the index"
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n[{i}] 👤 User: {test_case or '(empty message)'}")
        try:
            response = agent.chat(test_case)
            print(f"[{i}] 🤖 Agent: {response}")
        except Exception as e:
            print(f"[{i}] ❌ Error: {e}")
    
    print("\n✅ Error handling example completed")


async def main():
    """Run all examples."""
    print("🚀 Code Agent Examples")
    print("=" * 50)
    
    examples = [
        basic_chat_example,
        code_analysis_example,
        code_generation_example,
        project_analysis_example,
        context_management_example,
        error_handling_example
    ]
    
    for example in examples:
        try:
            await example()
            await asyncio.sleep(1)  # Brief pause between examples
        except Exception as e:
            logger.error(f"Example {example.__name__} failed", error=str(e))
            print(f"❌ {example.__name__} failed: {e}")
    
    print("\n🎉 All examples completed!")


if __name__ == "__main__":
    asyncio.run(main())