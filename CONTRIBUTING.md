# Contributing to Code Agent

We welcome contributions from the community! This document outlines the process for contributing to the Code Agent project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Code Standards](#code-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Issue Management](#issue-management)
- [Release Process](#release-process)

## Code of Conduct

By participating in this project, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md). Please report unacceptable behavior to [conduct@codeagent.dev](mailto:conduct@codeagent.dev).

## Getting Started

### Prerequisites

- Node.js 18+ or Python 3.9+ (depending on component)
- Git
- Docker (for containerized development)
- Your preferred code editor

### Development Setup

1. **Fork the repository**
   ```bash
   # Fork on GitHub, then clone your fork
   git clone https://github.com/your-username/code-agent.git
   cd code-agent
   ```

2. **Install dependencies**
   ```bash
   # For Node.js components
   npm install
   
   # For Python components  
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. **Set up environment**
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Edit .env with your local configuration
   # Add API keys for development (use test/sandbox keys)
   ```

4. **Start development services**
   ```bash
   # Start local development stack
   docker-compose up -d
   
   # Or run individual components
   npm run dev
   # or
   python -m uvicorn main:app --reload
   ```

5. **Verify setup**
   ```bash
   # Run health check
   curl http://localhost:3000/health
   
   # Run tests
   npm test
   # or  
   pytest
   ```

## Development Workflow

### Branch Strategy

We use a modified Git Flow:

- **`main`** - Production-ready code
- **`develop`** - Integration branch for features
- **`feature/*`** - New features and enhancements
- **`fix/*`** - Bug fixes
- **`hotfix/*`** - Critical production fixes
- **`docs/*`** - Documentation updates

### Creating a Feature

1. **Create feature branch**
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b feature/your-feature-name
   ```

2. **Make changes**
   - Write code following our standards
   - Add/update tests
   - Update documentation if needed

3. **Commit changes**
   ```bash
   # Stage changes
   git add .
   
   # Commit with conventional commit message
   git commit -m "feat: add code analysis endpoint"
   ```

4. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   # Create PR via GitHub interface
   ```

## Code Standards

### Commit Messages

We follow [Conventional Commits](https://conventionalcommits.org/):

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat` - New feature
- `fix` - Bug fix  
- `docs` - Documentation changes
- `style` - Code style changes (formatting, etc.)
- `refactor` - Code refactoring
- `test` - Adding/updating tests
- `chore` - Maintenance tasks

**Examples:**
```
feat(api): add code quality analysis endpoint
fix(parser): handle edge case in AST parsing
docs(readme): update installation instructions
test(analyzer): add unit tests for complexity metrics
```

### Code Style

#### JavaScript/TypeScript
- Use ESLint + Prettier configuration
- 2 spaces indentation
- Semicolons required
- Single quotes for strings

```javascript
// Good
const analyzeCode = (code, options = {}) => {
  return processor.analyze(code, options);
};

// Bad
const analyzeCode = ( code,options={} )=>{
    return processor.analyze( code,options )
}
```

#### Python
- Follow PEP 8
- Use Black formatter
- Type hints required for public APIs
- 4 spaces indentation

```python
# Good
def analyze_code(code: str, options: dict = None) -> AnalysisResult:
    """Analyze code quality and return results."""
    if options is None:
        options = {}
    return processor.analyze(code, options)

# Bad
def analyze_code(code,options={}):
    return processor.analyze(code,options)
```

### Pre-commit Hooks

Install pre-commit hooks to ensure code quality:

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

Our pre-commit configuration includes:
- Code formatting (Prettier, Black)
- Linting (ESLint, flake8)
- Type checking (TypeScript, mypy)
- Security scanning (bandit)
- Commit message validation

## Testing Guidelines

### Test Structure

```
tests/
├── unit/           # Unit tests
├── integration/    # Integration tests  
├── e2e/           # End-to-end tests
├── fixtures/      # Test data
└── helpers/       # Test utilities
```

### Writing Tests

#### Unit Tests
- Test individual functions/methods
- Mock external dependencies
- Aim for 90%+ coverage

```javascript
// JavaScript example
describe('CodeAnalyzer', () => {
  it('should analyze code complexity', () => {
    const analyzer = new CodeAnalyzer();
    const result = analyzer.analyzeComplexity('simple code');
    expect(result.score).toBe(1);
  });
});
```

```python
# Python example
def test_analyze_complexity():
    analyzer = CodeAnalyzer()
    result = analyzer.analyze_complexity("simple code")
    assert result.score == 1
```

#### Integration Tests
- Test component interactions
- Use test databases/services
- Verify API contracts

#### E2E Tests
- Test complete user workflows
- Use real or realistic environments
- Focus on critical paths

### Running Tests

```bash
# Run all tests
npm test
pytest

# Run specific test suites
npm run test:unit
npm run test:integration
pytest tests/unit/

# Run with coverage
npm run test:coverage
pytest --cov=src tests/

# Run tests in watch mode
npm run test:watch
pytest-watch
```

## Pull Request Process

### Before Creating PR

1. **Ensure tests pass**
   ```bash
   npm test
   pytest
   ```

2. **Run linting**
   ```bash
   npm run lint
   flake8 src/
   ```

3. **Update documentation**
   - Update README if needed
   - Add/update API docs
   - Update CHANGELOG.md

4. **Rebase on latest develop**
   ```bash
   git fetch origin
   git rebase origin/develop
   ```

### PR Template

When creating a PR, include:

```markdown
## Summary
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature  
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing performed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes (or marked as such)
```

### Review Process

1. **Automated checks** must pass:
   - Tests
   - Linting
   - Security scans
   - Build verification

2. **Code review** by maintainers:
   - At least one approval required
   - Address all feedback
   - Re-request review after changes

3. **Final verification**:
   - Integration tests in CI
   - Deployment to staging environment

## Issue Management

### Bug Reports

Use the bug report template:

```markdown
**Describe the bug**
Clear description of the issue

**To Reproduce**
Steps to reproduce:
1. Step 1
2. Step 2

**Expected behavior**
What should happen

**Environment:**
- OS: [e.g. macOS 12]
- Version: [e.g. 1.2.0]
- Language: [e.g. Python 3.9]
```

### Feature Requests

Use the feature request template:

```markdown
**Feature Description**
Clear description of the feature

**Use Case**
Why is this feature needed?

**Proposed Solution**
How should it work?

**Alternatives**
Other approaches considered
```

### Issue Labels

- `bug` - Something isn't working
- `enhancement` - New feature or improvement
- `documentation` - Documentation needs
- `good first issue` - Good for newcomers
- `help wanted` - Community help requested
- `priority/high` - High priority issue
- `status/blocked` - Blocked by dependency

## Release Process

### Versioning

We follow [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Workflow

1. **Prepare release**
   - Update CHANGELOG.md
   - Bump version numbers
   - Update documentation

2. **Create release branch**
   ```bash
   git checkout develop
   git checkout -b release/v1.2.0
   ```

3. **Final testing**
   - Run full test suite
   - Deploy to staging
   - Manual verification

4. **Merge and tag**
   ```bash
   git checkout main
   git merge release/v1.2.0
   git tag v1.2.0
   git push origin main --tags
   ```

5. **Deploy**
   - Automated deployment via CI/CD
   - Monitor production metrics
   - Update documentation

## Development Environment

### IDE Configuration

#### VS Code
Recommended extensions:
- ESLint
- Prettier
- Python
- Thunder Client (API testing)
- GitLens

#### Settings
```json
{
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  },
  "python.defaultInterpreter": "./venv/bin/python"
}
```

### Docker Development

```bash
# Build development image
docker build -t codeagent-dev .

# Run with volume mounts
docker run -v $(pwd):/app -p 3000:3000 codeagent-dev

# Use docker-compose for full stack
docker-compose -f docker-compose.dev.yml up
```

## Getting Help

### Communication Channels

- **GitHub Discussions** - General questions and ideas
- **GitHub Issues** - Bug reports and feature requests
- **Discord** - Real-time chat with maintainers
- **Email** - [dev@codeagent.dev](mailto:dev@codeagent.dev)

### Documentation

- **API Docs** - [API.md](API.md)
- **Architecture** - [ARCHITECTURE.md](ARCHITECTURE.md)
- **Deployment** - [RUNBOOK.md](RUNBOOK.md)

### Mentorship

New contributors can request mentorship by:
1. Commenting on `good first issue` tickets
2. Joining our Discord #newcomers channel
3. Attending monthly contributor calls

## Recognition

Contributors are recognized in:
- README.md contributors section
- Release notes
- Annual contributor awards
- Conference speaking opportunities

Thank you for contributing to Code Agent! 🚀