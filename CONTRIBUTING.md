# Contributing to ClauseCare 🤝

Thank you for your interest in contributing to ClauseCare! We're excited to build this platform together and democratize legal document understanding for India's diverse population.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Ways to Contribute](#ways-to-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Community](#community)

## Code of Conduct

By participating in this project, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md). We are committed to creating a welcoming and inclusive environment for all contributors.

## Getting Started

### Prerequisites

- Python 3.8+
- Node.js 16+
- Git
- Basic understanding of FastAPI, JavaScript, and machine learning concepts

### First Time Setup

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/yourusername/ClauseCare.git
   cd ClauseCare
   ```
3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/originalowner/ClauseCare.git
   ```
4. **Set up development environment** (see [Development Setup](#development-setup))

## Ways to Contribute

### 🔧 Code Contributions

#### Backend Development
- FastAPI endpoint development
- ML model integration
- Database schema design
- API optimization

#### Frontend Development
- UI/UX improvements
- Progressive Web App features
- Mobile responsiveness
- Accessibility enhancements

#### Machine Learning
- Model training and fine-tuning
- Dataset preparation
- Performance optimization
- Model evaluation

#### AI Agents
- CrewAI agent development
- Workflow orchestration
- Decision logic implementation
- Learning algorithms

### 🌐 Localization

#### Translation
- Legal document translation
- UI text localization
- Cultural adaptation
- Regional legal variations

#### Language Support
- New Indian language integration
- IndicTrans2 model improvements
- Voice interface development
- Regional dialect support

### 📚 Documentation

#### Technical Documentation
- API documentation
- Architecture guides
- Setup tutorials
- Code examples

#### User Documentation
- User guides
- Video tutorials
- FAQ sections
- Troubleshooting guides

### 🧪 Testing & Quality Assurance

#### Testing
- Unit test development
- Integration testing
- End-to-end testing
- Performance testing

#### Quality Assurance
- Bug reporting
- User acceptance testing
- Security auditing
- Accessibility testing

### 🎨 Design & UX

#### UI/UX Design
- Interface design
- User experience optimization
- Mobile-first design
- Accessibility improvements

#### Visual Assets
- Icon design
- Illustration creation
- Brand identity
- Marketing materials

### ⚖️ Legal & Domain Expertise

#### Legal Validation
- Contract review accuracy
- Risk assessment validation
- Legal terminology verification
- Compliance checking

#### Domain Knowledge
- Indian legal system expertise
- Regional law variations
- Cultural context
- Use case validation

## Development Setup

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Set up environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**:
   ```bash
   alembic upgrade head
   ```

6. **Run the application**:
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```

### ML Model Setup

1. **Download pre-trained models**:
   ```bash
   python scripts/download_models.py
   ```

2. **Set up vector database**:
   ```bash
   python scripts/setup_chroma.py
   ```

## Pull Request Process

### Before Submitting

1. **Sync with upstream**:
   ```bash
   git fetch upstream
   git checkout main
   git merge upstream/main
   ```

2. **Create feature branch**:
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Make your changes** following our coding standards

4. **Test your changes**:
   ```bash
   # Backend tests
   cd backend && pytest

   # Frontend tests
   cd frontend && npm test

   # Integration tests
   npm run test:e2e
   ```

5. **Update documentation** if needed

### Submitting the PR

1. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   ```

2. **Push to your fork**:
   ```bash
   git push origin feature/amazing-feature
   ```

3. **Create Pull Request** on GitHub with:
   - Clear description of changes
   - Related issue references
   - Screenshots (if UI changes)
   - Testing instructions

### PR Review Process

1. **Automated checks** must pass
2. **Code review** by maintainers
3. **Testing** on different environments
4. **Documentation** review
5. **Approval** and merge

## Coding Standards

### Python (Backend)

- **Style**: Follow PEP 8
- **Formatter**: Black
- **Linter**: Flake8
- **Type hints**: Use throughout
- **Docstrings**: Google style

```python
def process_document(file_path: str, language: str = "en") -> DocumentResult:
    """Process a legal document for analysis.
    
    Args:
        file_path: Path to the document file
        language: Document language code
        
    Returns:
        Processed document result with metadata
        
    Raises:
        FileNotFoundError: If document file doesn't exist
    """
    pass
```

### JavaScript (Frontend)

- **Style**: ESLint configuration
- **Formatter**: Prettier
- **Modern JS**: ES6+ features
- **Comments**: JSDoc style

```javascript
/**
 * Translate legal text to specified language
 * @param {string} text - Text to translate
 * @param {string} targetLang - Target language code
 * @returns {Promise<string>} Translated text
 */
async function translateText(text, targetLang) {
    // Implementation
}
```

### Git Commit Messages

Follow conventional commits:

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

## Testing Guidelines

### Backend Testing

```python
# Unit test example
def test_risk_assessment():
    """Test risk assessment functionality."""
    document = load_test_document()
    result = assess_risk(document)
    assert result.risk_score >= 0
    assert result.risk_score <= 1
```

### Frontend Testing

```javascript
// Component test example
describe('DocumentUpload', () => {
    test('should upload document successfully', () => {
        // Test implementation
    });
});
```

### Integration Testing

- API endpoint testing
- Database integration
- ML model integration
- Cross-service communication

## Documentation

### Code Documentation

- **Inline comments** for complex logic
- **Docstrings** for all functions/classes
- **README files** for each module
- **API documentation** with examples

### User Documentation

- **Setup guides** with screenshots
- **Feature tutorials** with examples
- **Troubleshooting** common issues
- **FAQ sections** for users

## Community

### Communication Channels

- **Discord**: [Join our community](https://discord.gg/clausecare)
- **GitHub Discussions**: For questions and ideas
- **GitHub Issues**: For bugs and feature requests
- **Weekly Meetings**: Contributor sync-ups

### Getting Help

1. **Check existing documentation**
2. **Search GitHub issues**
3. **Ask in Discord #help channel**
4. **Create detailed GitHub issue**

### Recognition

Contributors are recognized through:

- **Contributors page** on our website
- **GitHub contributors** section
- **Release notes** mentions
- **Community spotlights**

## Issue Reporting

### Bug Reports

When reporting bugs, include:

- **Environment details** (OS, browser, versions)
- **Steps to reproduce**
- **Expected behavior**
- **Actual behavior**
- **Screenshots/logs** if applicable

### Feature Requests

When suggesting features:

- **Use case description**
- **Problem statement**
- **Proposed solution**
- **Alternative approaches**
- **Implementation considerations**

### Priority Labels

- `critical` - System breaking issues
- `high` - Important features/fixes
- `medium` - Standard priority
- `low` - Nice to have
- `good-first-issue` - Beginner friendly

## Legal Considerations

### Intellectual Property

- All contributions are licensed under MIT
- Ensure you have rights to contributed code
- No proprietary code or assets
- Attribution for external resources

### Data Privacy

- No personal data in code/docs
- Follow GDPR compliance
- Secure handling of legal documents
- Privacy-first development

---

## Thank You! 🙏

Your contributions help make legal services more accessible to millions of Indians. Every contribution, no matter how small, makes a difference in democratizing legal understanding.

**Together, we're building the future of legal technology in India!**

---

For questions about contributing, reach out to us at [clausecare@example.com](mailto:clausecare@example.com) or join our [Discord community](https://discord.gg/clausecare).