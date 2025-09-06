# API Documentation

## Overview

The Code Agent provides a RESTful API for programmatic access to all functionality. The API supports JSON request/response formats and follows standard HTTP conventions.

## Base URL

```
Development: http://localhost:3000/api/v1
Production:  https://api.codeagent.dev/v1
```

## Authentication

### API Key Authentication
Include your API key in the `Authorization` header:

```http
Authorization: Bearer your-api-key-here
```

### OAuth 2.0 (Web Applications)
For web integrations, use OAuth 2.0 flow:

```http
Authorization: Bearer oauth-access-token
```

## Rate Limiting

- **Free Tier**: 100 requests/hour
- **Pro Tier**: 1,000 requests/hour  
- **Enterprise**: Custom limits

Rate limit headers are included in all responses:
```http
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1609459200
```

## Common Response Format

### Success Response
```json
{
  "success": true,
  "data": { /* response data */ },
  "metadata": {
    "timestamp": "2024-01-01T00:00:00Z",
    "version": "v1",
    "requestId": "req_123456"
  }
}
```

### Error Response
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input parameters",
    "details": {
      "field": "language",
      "reason": "Unsupported language: 'cobol'"
    }
  },
  "metadata": {
    "timestamp": "2024-01-01T00:00:00Z",
    "requestId": "req_123456"
  }
}
```

## Core Endpoints

### Code Analysis

#### Analyze Code Quality
```http
POST /analyze/quality
```

**Request Body:**
```json
{
  "code": "string",
  "language": "javascript|python|go|rust|typescript",
  "options": {
    "includeMetrics": true,
    "includesuggestions": true,
    "severity": "error|warning|info"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "quality_score": 85,
    "metrics": {
      "complexity": 12,
      "maintainability": 78,
      "test_coverage": 92
    },
    "issues": [
      {
        "type": "warning",
        "line": 45,
        "column": 12,
        "message": "Variable 'temp' could be renamed to be more descriptive",
        "rule": "naming-convention"
      }
    ],
    "suggestions": [
      {
        "type": "refactor",
        "description": "Extract method to reduce complexity",
        "location": {
          "start": { "line": 10, "column": 1 },
          "end": { "line": 25, "column": 1 }
        }
      }
    ]
  }
}
```

#### Analyze Dependencies
```http
POST /analyze/dependencies
```

**Request Body:**
```json
{
  "files": [
    {
      "path": "src/main.js",
      "content": "string"
    }
  ],
  "language": "javascript",
  "include_dev": false
}
```

### Code Generation

#### Generate Code from Description
```http
POST /generate/code
```

**Request Body:**
```json
{
  "description": "Create a function that validates email addresses",
  "language": "python",
  "context": {
    "framework": "fastapi",
    "style": "async"
  },
  "options": {
    "include_tests": true,
    "include_docstrings": true,
    "max_length": 1000
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "code": "async def validate_email(email: str) -> bool:\n    \"\"\"Validate email address format.\n    \n    Args:\n        email: Email address to validate\n    \n    Returns:\n        bool: True if email is valid, False otherwise\n    \"\"\"\n    import re\n    pattern = r'^[\\w\\.-]+@[\\w\\.-]+\\.\\w+$'\n    return bool(re.match(pattern, email))",
    "tests": "async def test_validate_email():\n    assert await validate_email('test@example.com') == True\n    assert await validate_email('invalid-email') == False",
    "metadata": {
      "estimated_lines": 12,
      "complexity": "low",
      "dependencies": ["re"]
    }
  }
}
```

#### Generate Tests
```http
POST /generate/tests
```

**Request Body:**
```json
{
  "code": "def fibonacci(n): return n if n <= 1 else fibonacci(n-1) + fibonacci(n-2)",
  "language": "python",
  "test_framework": "pytest",
  "coverage_target": 95
}
```

### Code Refactoring

#### Refactor Code
```http
POST /refactor
```

**Request Body:**
```json
{
  "code": "string",
  "language": "javascript",
  "refactoring_type": "extract_method|rename_variable|simplify|optimize",
  "target": {
    "start_line": 10,
    "end_line": 25
  },
  "options": {
    "preserve_behavior": true,
    "optimize_imports": true
  }
}
```

### Documentation Generation

#### Generate Documentation
```http
POST /generate/docs
```

**Request Body:**
```json
{
  "files": [
    {
      "path": "src/api.py",
      "content": "string"
    }
  ],
  "format": "markdown|html|json",
  "include_private": false,
  "include_examples": true
}
```

## Project Management Endpoints

### Project Analysis

#### Analyze Project Structure
```http
POST /projects/analyze
```

**Request Body:**
```json
{
  "repository_url": "https://github.com/user/repo",
  "branch": "main",
  "include_metrics": true
}
```

#### Get Project Insights  
```http
GET /projects/{project_id}/insights
```

**Response:**
```json
{
  "success": true,
  "data": {
    "overview": {
      "total_files": 156,
      "total_lines": 12450,
      "languages": {
        "javascript": 65,
        "python": 25,
        "yaml": 10
      }
    },
    "quality": {
      "average_score": 82,
      "test_coverage": 75,
      "technical_debt_hours": 24
    },
    "recommendations": [
      {
        "priority": "high",
        "category": "testing",
        "description": "Increase test coverage for authentication module"
      }
    ]
  }
}
```

## Batch Operations

### Batch Code Processing
```http
POST /batch/process
```

**Request Body:**
```json
{
  "operations": [
    {
      "type": "analyze",
      "id": "op1",
      "payload": { /* analyze request body */ }
    },
    {
      "type": "generate",
      "id": "op2", 
      "payload": { /* generate request body */ }
    }
  ],
  "options": {
    "parallel": true,
    "fail_fast": false
  }
}
```

## Webhook Integration

### Register Webhook
```http
POST /webhooks
```

**Request Body:**
```json
{
  "url": "https://your-app.com/webhook",
  "events": ["analysis.completed", "generation.completed"],
  "secret": "webhook-secret-key"
}
```

### Webhook Event Format
```json
{
  "event": "analysis.completed",
  "timestamp": "2024-01-01T00:00:00Z",
  "data": {
    "request_id": "req_123",
    "status": "completed",
    "result": { /* API response data */ }
  },
  "signature": "sha256=..."
}
```

## Error Codes

| Code | Description | HTTP Status |
|------|-------------|-------------|
| `INVALID_API_KEY` | API key missing or invalid | 401 |
| `RATE_LIMIT_EXCEEDED` | Too many requests | 429 |
| `VALIDATION_ERROR` | Invalid request parameters | 400 |
| `UNSUPPORTED_LANGUAGE` | Language not supported | 400 |
| `PROCESSING_ERROR` | Internal processing failure | 500 |
| `EXTERNAL_SERVICE_ERROR` | LLM or external service unavailable | 503 |
| `TIMEOUT_ERROR` | Request processing timeout | 504 |

## SDK and Client Libraries

### JavaScript/Node.js
```bash
npm install @codeagent/client
```

```javascript
import { CodeAgent } from '@codeagent/client';

const client = new CodeAgent({
  apiKey: 'your-api-key',
  baseUrl: 'https://api.codeagent.dev/v1'
});

const analysis = await client.analyze.quality({
  code: 'function hello() { console.log("Hello"); }',
  language: 'javascript'
});
```

### Python
```bash
pip install codeagent-client
```

```python
from codeagent import CodeAgent

client = CodeAgent(api_key='your-api-key')

analysis = client.analyze.quality(
    code='def hello(): print("Hello")',
    language='python'
)
```

### cURL Examples

#### Analyze Code Quality
```bash
curl -X POST https://api.codeagent.dev/v1/analyze/quality \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "function add(a, b) { return a + b; }",
    "language": "javascript"
  }'
```

#### Generate Code
```bash
curl -X POST https://api.codeagent.dev/v1/generate/code \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Sort an array of numbers in ascending order",
    "language": "python",
    "options": { "include_tests": true }
  }'
```

## Changelog

- **v1.0** - Initial API release
- **v1.1** - Added batch operations and webhook support
- **v1.2** - Enhanced error handling and rate limiting

## Support

- **API Issues**: [GitHub Issues](https://github.com/your-org/code-agent/issues)
- **Documentation**: [Developer Portal](https://docs.codeagent.dev)
- **Status Page**: [status.codeagent.dev](https://status.codeagent.dev)

---

*Last Updated: 2024-01-01*