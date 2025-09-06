# Code Agent

> An intelligent coding assistant and automation platform

## Overview

Code Agent is designed to be an intelligent coding assistant that helps developers with various tasks including code analysis, generation, refactoring, and project automation.

## Features

- 🤖 **Intelligent Code Analysis** - Deep understanding of codebases and patterns
- 🔧 **Automated Refactoring** - Smart code transformations and improvements  
- 📝 **Documentation Generation** - Automatic creation of comprehensive documentation
- 🧪 **Test Generation** - Intelligent test case creation and coverage analysis
- 🚀 **Deployment Automation** - Streamlined CI/CD and deployment workflows
- 🌐 **Multi-Language Support** - Advanced context extraction for Python, JavaScript, TypeScript, Java, Go, C#, and ASPX
- 🧠 **LLM-Enhanced Analysis** - Optional OpenAI integration for superior C# code understanding

## Quick Start

### Prerequisites

- Node.js 18+ or Python 3.9+ (depending on implementation)
- Git
- Optional: OpenAI API key for enhanced C# analysis

### Installation

```bash
git clone https://github.com/your-org/code-agent.git
cd code-agent

# Install dependencies (update when package.json is created)
npm install
# or
pip install -r requirements.txt

# Optional: Set up OpenAI API key for enhanced C# analysis
export OPENAI_API_KEY=your_api_key_here
```

### Basic Usage

```bash
# Start the agent
npm start
# or
python main.py

# Run tests
npm test
# or
pytest
```

## Project Structure

```
code-agent/
├── src/                 # Source code
├── tests/              # Test files
├── docs/               # Additional documentation
├── scripts/            # Build and utility scripts
├── config/             # Configuration files
└── README.md          # This file
```

## Architecture

The Code Agent follows a modular architecture with clear separation of concerns:

- **Core Engine** - Main processing and decision-making logic
- **Language Processors** - Language-specific analysis and generation
- **Memory System** - Context and learning capabilities
- **API Layer** - External interfaces and integrations

For detailed architecture information, see [ARCHITECTURE.md](./ARCHITECTURE.md).

## Advanced Context Extraction

Code Agent includes sophisticated context extraction capabilities that understand code structure across multiple languages:

### Supported Languages

| Language | Features |
|----------|----------|
| **Python** | AST-based analysis, docstrings, type hints, decorators, complexity scoring |
| **JavaScript/TypeScript** | Function/class extraction, ES6+ syntax, import analysis |
| **Java** | Class hierarchy, method signatures, package imports |
| **Go** | Function analysis, package imports, receiver methods |
| **C#** | 🚀 **Enhanced with LLM** - Methods, classes, XML docs, attributes, inheritance |
| **ASPX** | Server controls, code-behind blocks, page directives |

### C# Enhanced Analysis

The C# processor features optional LLM integration for superior code understanding:

```python
from context_extraction_enhancement import AdvancedContextExtractor

# Enable LLM-enhanced C# analysis
extractor = AdvancedContextExtractor(
    use_llm_for_csharp=True,
    openai_api_key="your-api-key"  # or set OPENAI_API_KEY env var
)

context = extractor.extract_file_context('Controller.cs', code_content, 'csharp')
```

**LLM Analysis Benefits:**
- Accurate method signature parsing with complex generics
- Proper inheritance hierarchy detection
- XML documentation extraction
- Attribute/annotation recognition
- Complexity estimation
- Automatic fallback to regex-based parsing if LLM unavailable

### ASPX Web Forms Support

Specialized support for ASP.NET Web Forms applications:
- Server control extraction (`<asp:Button>`, `<asp:GridView>`, etc.)
- Code-behind block analysis (`<% %>`, `<script runat="server">`)
- Page directive parsing (`<%@ Page %>`, `<%@ Master %>`)
- Control property extraction
- Purpose detection (login pages, admin interfaces, data forms)

### Usage Example

```python
# Test the context extraction
extractor = AdvancedContextExtractor()

# Extract from C# file
csharp_context = extractor.extract_file_context(
    'UserController.cs', 
    csharp_code, 
    'csharp'
)

print(f"Found {len(csharp_context.functions)} methods")
print(f"Found {len(csharp_context.classes)} classes") 
print(f"Tags: {', '.join(csharp_context.context_tags)}")
```

## API Documentation

See [API.md](./API.md) for comprehensive API documentation including endpoints, request/response formats, and examples.

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines on:

- Code style and conventions
- Testing requirements
- Pull request process
- Development setup

## Operations

For deployment and operational procedures, see [RUNBOOK.md](./RUNBOOK.md).

## Changelog

See [CHANGELOG.md](./CHANGELOG.md) for release history and version notes.

## License

[MIT License](LICENSE) - See LICENSE file for details.

## Support

- 📖 [Documentation](./docs/)
- 🐛 [Issue Tracker](https://github.com/your-org/code-agent/issues)
- 💬 [Discussions](https://github.com/your-org/code-agent/discussions)

---

**Status**: 🚧 Project in early development - structure and APIs subject to change