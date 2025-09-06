# LangChain Code Agent

A sophisticated AI-powered coding assistant built with LangChain, OpenAI, and Langfuse for intelligent code analysis, generation, and project management.

## Features

🤖 **Intelligent Code Analysis**
- Deep code structure analysis
- Quality assessment and recommendations
- Performance optimization suggestions
- Security vulnerability detection

🎯 **Context-Aware Code Generation**
- Requirements-based code generation
- Multiple programming languages support
- Framework-specific templates
- Integration with existing codebases

🔍 **Semantic Code Search**
- Vector-based similarity search
- Cross-language pattern matching
- Code reuse recommendations
- Documentation generation

📊 **Project Management**
- Multi-file project analysis
- Dependency tracking
- Architecture visualization
- Technical debt assessment

🔧 **Advanced Orchestration**
- Task planning and execution
- Parallel processing capabilities
- Error handling and recovery
- Performance monitoring

## Architecture

Based on the Code Agent architecture documented in the parent project, this implementation provides:

### Core Components

- **Request Router**: Handles incoming requests and routing
- **Task Orchestrator**: Manages complex multi-step operations
- **Context Manager**: Maintains conversation and project context
- **Language Processors**: Pluggable language-specific analyzers

### External Integrations

- **OpenAI GPT-4**: Advanced language understanding and generation
- **Langfuse**: Comprehensive LLM observability and tracing
- **ChromaDB**: Vector storage for semantic code search
- **Redis**: Caching and session management

## Installation

### Prerequisites

- Python 3.9+
- OpenAI API key
- Langfuse account (optional but recommended)

### Setup

1. **Clone the repository**
   ```bash
   cd langchain-agent
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

5. **Required environment variables**
   ```bash
   OPENAI_API_KEY=sk-your-openai-api-key-here
   LANGFUSE_PUBLIC_KEY=pk_lf_your-public-key-here
   LANGFUSE_SECRET_KEY=sk_lf_your-secret-key-here
   LANGFUSE_HOST=https://cloud.langfuse.com
   ```

## Usage

### Quick Start

```bash
# Interactive chat mode
python main.py --demo chat

# Project analysis mode
python main.py --demo project
```

### Basic Usage

```python
from src.agents.code_agent import CodeAgent

# Create agent instance
agent = CodeAgent(session_id="my_session", user_id="user123")

# Chat with the agent
response = agent.chat("Analyze this Python code: def hello(): print('world')")
print(response)

# Generate code
response = agent.chat("Generate a function that calculates fibonacci numbers")
print(response)
```

### Project Analysis

```python
import asyncio
from src.agents.code_agent import CodeAgent

async def analyze_project():
    agent = CodeAgent("project_session")
    
    project_files = [
        {
            "path": "main.py",
            "content": "def main(): print('Hello, World!')",
            "language": "python"
        }
    ]
    
    results = await agent.analyze_project(project_files)
    print(f"Analysis completed: {results}")

asyncio.run(analyze_project())
```

### Advanced Features

```python
# Context management
agent.get_conversation_history()
agent.clear_context()

# Agent status
status = agent.get_status()
print(status)

# Search similar code
response = agent.chat("Search for functions that handle file operations")
```

## Examples

Run the comprehensive examples:

```bash
python examples/basic_usage.py
```

This includes demonstrations of:
- Basic chat interactions
- Code analysis capabilities
- Code generation features
- Project analysis workflows
- Context management
- Error handling

## Configuration

### Application Settings

Key configuration options in `config/settings.py`:

```python
# LLM Configuration
OPENAI_MODEL = "gpt-4-turbo-preview"
OPENAI_TEMPERATURE = 0.1
OPENAI_MAX_TOKENS = 2000

# Agent Behavior
AGENT_MAX_ITERATIONS = 10
AGENT_TIMEOUT_SECONDS = 300

# Supported Languages
SUPPORTED_LANGUAGES = ["python", "javascript", "typescript", "go", "rust"]
```

### Logging

Structured logging with different levels:

```bash
# Development (pretty console output)
LOG_LEVEL=DEBUG

# Production (JSON format)
LOG_LEVEL=INFO
```

### Vector Store

ChromaDB configuration for code embeddings:

```bash
CHROMA_PERSIST_DIRECTORY=./data/chroma
CHROMA_HOST=localhost
CHROMA_PORT=8000
```

## Tools and Capabilities

### Available Tools

1. **Code Analyzer**
   - Structure analysis
   - Quality metrics
   - Complexity assessment
   - Best practice validation

2. **Code Generator**
   - Requirements-based generation
   - Template-driven creation
   - Framework-specific code
   - Integration patterns

3. **Code Search**
   - Semantic similarity search
   - Pattern matching
   - Cross-language search
   - Documentation retrieval

4. **Context Manager**
   - Conversation history
   - Project state
   - Session management
   - Knowledge persistence

### Language Support

- **Python**: Full support with AST analysis
- **JavaScript/TypeScript**: ES2023+ features
- **Go**: Modules and generics support
- **Rust**: 2021 edition features
- **Java, C++, C#**: Basic support

## Monitoring and Observability

### Langfuse Integration

Comprehensive tracing of:
- LLM calls and token usage
- Agent reasoning steps
- Tool executions
- Performance metrics
- Error tracking

Access your traces at: https://cloud.langfuse.com

### Logging

Structured logging captures:
- Agent interactions
- Function call details
- Performance metrics
- Error contexts

### Metrics

Performance monitoring includes:
- Response times
- Success rates
- Resource usage
- Cache hit rates

## Error Handling

Robust error handling with:
- Automatic retries with exponential backoff
- Graceful degradation
- Circuit breaker patterns
- Comprehensive error context

### Custom Exceptions

- `CodeAnalysisError`: Code parsing/analysis failures
- `CodeGenerationError`: Generation process errors
- `ContextError`: Context management issues
- `ExternalServiceError`: API/service failures

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_code_agent.py
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

### Development Mode

```bash
# Enable development logging
export APP_ENV=development
export LOG_LEVEL=DEBUG

# Run with auto-reload
python -m uvicorn main:app --reload
```

## Performance Considerations

### Optimization Strategies

- **Caching**: Multi-layer caching for analysis results
- **Batching**: Parallel processing of multiple files
- **Lazy Loading**: On-demand resource loading
- **Connection Pooling**: Efficient database connections

### Scaling

- **Horizontal**: Stateless design allows easy scaling
- **Async Processing**: Non-blocking I/O operations
- **Queue Management**: Task orchestration and prioritization

## Security

### Best Practices

- API key encryption and secure storage
- Input validation and sanitization
- Rate limiting and throttling
- Audit logging for security events

### Data Privacy

- Conversation data isolation
- Optional data encryption
- Configurable retention policies
- GDPR compliance features

## Troubleshooting

### Common Issues

1. **OpenAI API Errors**
   ```bash
   # Check API key
   export OPENAI_API_KEY=your-key-here
   
   # Verify quota and limits
   curl -H "Authorization: Bearer $OPENAI_API_KEY" https://api.openai.com/v1/models
   ```

2. **ChromaDB Issues**
   ```bash
   # Clear vector store
   rm -rf ./data/chroma
   
   # Restart ChromaDB
   docker restart chromadb
   ```

3. **Memory Issues**
   ```bash
   # Increase memory limits
   export OPENAI_MAX_TOKENS=1000
   export AGENT_MAX_ITERATIONS=5
   ```

### Debugging

Enable debug logging:
```bash
export LOG_LEVEL=DEBUG
python main.py --demo chat
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure code quality checks pass
5. Submit a pull request

### Code Style

- Follow PEP 8 for Python code
- Use type hints
- Add comprehensive docstrings
- Include unit tests

## License

MIT License - see [LICENSE](../LICENSE) file for details.

## Support

- 📧 Email: support@codeagent.dev
- 🐛 Issues: [GitHub Issues](https://github.com/your-org/code-agent/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/your-org/code-agent/discussions)

## Changelog

### v0.1.0 (Current)
- Initial implementation with LangChain and OpenAI
- Basic code analysis and generation
- Langfuse integration for observability
- Context management and persistence
- Project analysis capabilities
- Comprehensive error handling

---

**Built with ❤️ using LangChain, OpenAI, and Langfuse**