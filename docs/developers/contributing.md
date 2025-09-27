# Contributing to ChordMaster

Welcome to the ChordMaster project! We're excited to have you contribute to this advanced chord progression generation and analysis system.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Development Workflow](#development-workflow)
3. [Code Standards](#code-standards)
4. [Testing](#testing)
5. [Documentation](#documentation)
6. [Pull Request Process](#pull-request-process)
7. [Community Guidelines](#community-guidelines)

## Getting Started

### Prerequisites

Before contributing to ChordMaster, ensure you have:

- **Python**: 3.8-3.11 (3.9+ recommended)
- **Git**: 2.20 or higher
- **Virtual Environment**: venv, conda, or similar
- **Code Editor**: VS Code, PyCharm, or similar with Python support
- **Node.js**: 16+ (for GUI development)
- **Music Theory Knowledge**: Basic understanding of chords and progressions

### Development Environment Setup

#### 1. Fork and Clone Repository
```bash
# Fork the repository on GitHub
# Clone your fork
git clone https://github.com/your-username/chordmaster.git
cd chordmaster

# Add upstream remote
git remote add upstream https://github.com/chordmaster/chordmaster.git
```

#### 2. Create Virtual Environment
```bash
# Using venv
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Using conda
conda create -n chordmaster python=3.9
conda activate chordmaster
```

#### 3. Install Dependencies
```bash
# Core dependencies
pip install -e .

# Development dependencies
pip install -e .[dev]

# GUI dependencies (if working on frontend)
cd gui/web
npm install
cd ../..
```

#### 4. Verify Setup
```bash
# Test CLI
chordmaster --version

# Test imports
python -c "import chordmaster; print('✓ Core import successful')"

# Test GUI (if installed)
cd gui/web && npm run build && cd ../..
```

### Project Structure Overview

```
chordmaster/
├── chordmaster/           # Main package
│   ├── cli/              # Command-line interface
│   │   ├── tools/        # CLI tools (generate, vectorize, etc.)
│   │   └── base.py       # CLI framework
│   ├── config/           # Configuration management
│   ├── gui/              # Graphical user interface
│   │   ├── web/          # React frontend
│   │   └── components/   # GUI components
│   ├── plugins/          # Plugin system
│   ├── core/             # Core functionality
│   └── utils/            # Utility functions
├── docs/                 # Documentation
├── tests/                # Test suite
├── setup/                # Setup and configuration
└── scripts/              # Development scripts
```

## Development Workflow

### Branch Strategy

We use a structured branching strategy:

#### Main Branches
- **`main`**: Production-ready code, tagged releases
- **`develop`**: Integration branch for features

#### Feature Branches
- **`feature/feature-name`**: New features
- **`bugfix/issue-description`**: Bug fixes
- **`hotfix/critical-issue`**: Critical fixes
- **`docs/documentation-update`**: Documentation changes

#### Creating Feature Branches
```bash
# Create and switch to feature branch
git checkout -b feature/amazing-new-feature

# Or for bug fixes
git checkout -b bugfix/fix-chord-generation-bug

# Or for documentation
git checkout -b docs/update-installation-guide
```

### Development Process

#### 1. Create Issues
Before starting work, create a GitHub issue describing:
- What you're implementing
- Why it's needed
- How you'll implement it
- Any questions or concerns

#### 2. Implement Changes
```bash
# Make your changes
# Add tests
# Update documentation
# Run tests locally
```

#### 3. Test Thoroughly
```bash
# Run full test suite
pytest

# Run specific test categories
pytest tests/test_generation.py -v
pytest tests/test_vectorization.py -v
pytest tests/test_database.py -v

# Run with coverage
pytest --cov=chordmaster --cov-report=html

# Test GUI (if applicable)
cd gui/web && npm test && cd ../..
```

#### 4. Update Documentation
- Update docstrings for new/modified functions
- Add examples to documentation
- Update README if needed
- Add tutorial if introducing new workflow

#### 5. Commit Changes
```bash
# Stage changes
git add .

# Write clear commit message
git commit -m "feat: add support for custom chord voicings

- Implement voicing selection algorithm
- Add voicing parameter to generator
- Update CLI and GUI interfaces
- Add comprehensive tests
- Update documentation with examples"

# Follow conventional commit format:
# feat: new feature
# fix: bug fix
# docs: documentation
# style: formatting
# refactor: code restructuring
# test: adding tests
# chore: maintenance
```

#### 6. Push and Create Pull Request
```bash
# Push to your branch
git push origin feature/amazing-new-feature

# Create pull request on GitHub
# Fill out PR template with:
# - Summary of changes
# - Motivation and context
# - Screenshots (if GUI changes)
# - Testing performed
# - Related issues
```

### Code Review Process

#### What to Expect
1. **Automated Checks**: GitHub Actions will run tests
2. **Initial Review**: Maintainers review within 2-3 days
3. **Feedback**: Address any requested changes
4. **Approval**: Get approval from at least one maintainer
5. **Merge**: PR merged to develop branch

#### Review Criteria
- **Functionality**: Does it work as intended?
- **Code Quality**: Follows standards and best practices?
- **Tests**: Comprehensive test coverage?
- **Documentation**: Updated and clear?
- **Performance**: No negative performance impact?
- **Security**: No security vulnerabilities?

## Code Standards

### Python Standards

#### PEP 8 Compliance
```python
# ✅ Good
def calculate_chord_similarity(chord_a, chord_b):
    """Calculate similarity between two chords."""
    if not chord_a or not chord_b:
        return 0.0

    similarity = sum(a == b for a, b in zip(chord_a, chord_b))
    return similarity / max(len(chord_a), len(chord_b))

# ❌ Avoid
def calcChordSim(a,b):
    if(not a or not b):
        return 0.0
    sim=sum(a==b for a,b in zip(a,b))
    return sim/max(len(a),len(b))
```

#### Type Hints
```python
# ✅ Use type hints
from typing import List, Optional, Dict, Any
from music21 import chord

def analyze_progression(
    chords: List[chord.Chord],
    key: str,
    mode: str,
    complexity: int = 3
) -> Dict[str, Any]:
    """Analyze chord progression characteristics."""
    # Implementation
    pass

# ✅ Use Union for optional types
from typing import Union

def get_chord_by_name(name: str) -> Union[chord.Chord, None]:
    """Get chord object by name."""
    # Implementation
    pass
```

#### Docstrings
```python
def generate_chord_progression(
    key: str,
    mode: str,
    length: int,
    complexity: int = 3
) -> List[chord.Chord]:
    """
    Generate a chord progression using Markov chains.

    This function creates harmonically coherent chord progressions
    using advanced Markov chain algorithms with musical constraints.

    Args:
        key: Root key for the progression (e.g., 'C', 'D#', 'Bb')
        mode: Musical mode (e.g., 'major', 'minor', 'dorian')
        length: Number of chords in the progression (4-32)
        complexity: Harmonic complexity level (1-5)

    Returns:
        List of chord.Chord objects representing the progression

    Raises:
        ValueError: If parameters are invalid
        ChordMasterError: If generation fails

    Example:
        >>> progression = generate_chord_progression('C', 'major', 8, 3)
        >>> len(progression)
        8
        >>> str(progression[0])
        'C'
    """
    # Implementation
    pass
```

### Import Organization
```python
# ✅ Standard library imports first
import os
import sys
from typing import List, Dict, Any

# ✅ Third-party imports second
import numpy as np
from music21 import chord, stream
from chromadb import Client

# ✅ Local imports last
from ..core.generator import ChordGenerator
from ..utils.validation import validate_parameters
```

### Error Handling
```python
# ✅ Comprehensive error handling
from ..exceptions import ChordMasterError, ValidationError

def process_midi_file(file_path: str) -> Dict[str, Any]:
    """Process MIDI file with comprehensive error handling."""
    try:
        # Validate input
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"MIDI file not found: {file_path}")

        if not file_path.endswith(('.mid', '.midi')):
            raise ValidationError(f"Invalid file format: {file_path}")

        # Process file
        midi_data = load_midi_file(file_path)

        # Additional processing
        analysis = analyze_midi(midi_data)

        return {
            'success': True,
            'data': analysis,
            'file_path': file_path
        }

    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        raise ChordMasterError(f"MIDI file not found: {file_path}")

    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        raise

    except Exception as e:
        logger.error(f"Unexpected error processing {file_path}: {e}")
        raise ChordMasterError(f"Failed to process MIDI file: {e}")
```

### Testing Standards

#### Unit Tests
```python
# tests/test_chord_generator.py
import pytest
from unittest.mock import Mock, patch
from chordmaster.core.generator import ChordGenerator

class TestChordGenerator:
    """Test suite for ChordGenerator."""

    def setup_method(self):
        """Set up test fixtures."""
        self.generator = ChordGenerator()

    def test_generate_major_progression(self):
        """Test generation of major key progression."""
        chords = self.generator.generate('C', 'major', 8, 3)

        assert len(chords) == 8
        assert all(isinstance(chord, chord.Chord) for chord in chords)
        assert str(chords[0]) == 'C'  # Should start with tonic

    def test_invalid_key_raises_error(self):
        """Test that invalid key raises appropriate error."""
        with pytest.raises(ValidationError):
            self.generator.generate('H', 'major', 8, 3)

    def test_length_constraints(self):
        """Test that length constraints are enforced."""
        # Minimum length
        chords = self.generator.generate('C', 'major', 4, 1)
        assert len(chords) == 4

        # Maximum length
        chords = self.generator.generate('C', 'major', 32, 1)
        assert len(chords) == 32

        # Invalid length
        with pytest.raises(ValidationError):
            self.generator.generate('C', 'major', 2, 1)
```

#### Integration Tests
```python
# tests/test_cli_integration.py
import subprocess
import json
import tempfile
import os

def test_cli_generate_command():
    """Test CLI generate command end-to-end."""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_file = os.path.join(tmpdir, 'test_progression.json')

        # Run CLI command
        result = subprocess.run([
            'chordmaster', 'generate',
            '--key', 'C',
            '--mode', 'major',
            '--length', '8',
            '--output-file', output_file
        ], capture_output=True, text=True)

        assert result.returncode == 0

        # Verify output
        with open(output_file, 'r') as f:
            data = json.load(f)

        assert 'chords' in data
        assert len(data['chords']) == 8
        assert data['metadata']['key'] == 'C'
```

## Testing

### Running Tests

#### Full Test Suite
```bash
# Run all tests
pytest

# With verbose output
pytest -v

# With coverage report
pytest --cov=chordmaster --cov-report=html
```

#### Specific Test Categories
```bash
# Core functionality
pytest tests/test_core/

# CLI tools
pytest tests/test_cli/

# GUI components
pytest tests/test_gui/

# Integration tests
pytest tests/test_integration/
```

#### Performance Tests
```bash
# Benchmark tests
pytest tests/test_benchmarks/ -v

# Memory profiling
python -m memory_profiler pytest tests/test_performance.py
```

### Writing Tests

#### Test Structure
```
tests/
├── test_core/
│   ├── test_generator.py
│   ├── test_vectorizer.py
│   └── test_database.py
├── test_cli/
│   ├── test_generate.py
│   ├── test_vectorize.py
│   └── test_database_cli.py
├── test_gui/
│   ├── test_components.py
│   └── test_integration.py
└── test_integration/
    ├── test_full_workflow.py
    └── test_api_endpoints.py
```

#### Test Guidelines
1. **One Assertion per Test**: Keep tests focused
2. **Descriptive Names**: Use `test_feature_under_test_scenario`
3. **Arrange-Act-Assert**: Clear test structure
4. **Mock External Dependencies**: Isolate unit tests
5. **Test Edge Cases**: Include boundary and error cases
6. **Test Integration Points**: Verify component interactions

## Documentation

### Documentation Requirements

#### Code Documentation
- **Module Docstrings**: Every module needs a docstring
- **Function Docstrings**: All public functions need docstrings
- **Class Docstrings**: All classes need comprehensive docstrings
- **Inline Comments**: Complex logic needs explanation

#### User Documentation
- **README Updates**: Update main README for new features
- **Tutorial Updates**: Add/update tutorials for new workflows
- **API Documentation**: Update API docs for new endpoints
- **Examples**: Provide practical examples

### Documentation Workflow

#### Before Implementing
```bash
# 1. Create issue describing documentation needs
# 2. Update relevant documentation
# 3. Get feedback on documentation changes
```

#### During Implementation
```bash
# 1. Write docstrings as you code
# 2. Add inline comments for complex logic
# 3. Create example scripts
```

#### After Implementation
```bash
# 1. Update README if needed
# 2. Add/update tutorials
# 3. Update API documentation
# 4. Create changelog entry
```

### Documentation Tools

#### Sphinx Documentation
```bash
# Install documentation dependencies
pip install sphinx sphinx-rtd-theme

# Build documentation
cd docs/
sphinx-build . _build/html

# Serve documentation
cd _build/html
python -m http.server 8001
```

#### API Documentation
```bash
# Generate API docs
sphinx-apidoc -f -o docs/api ../chordmaster

# Update existing docs
sphinx-build docs _build/html
```

## Pull Request Process

### PR Requirements

#### Before Submitting
- [ ] **Issue Created**: Related issue exists
- [ ] **Tests Pass**: All tests passing locally
- [ ] **Documentation Updated**: Docs reflect changes
- [ ] **Code Reviewed**: Self-reviewed code
- [ ] **Examples Work**: Provided examples function

#### PR Description
```markdown
## Summary
Brief description of changes

## Motivation
Why this change is needed

## Changes
- Detail 1: What changed
- Detail 2: How it changed
- Detail 3: Impact of changes

## Testing
- Test 1: What was tested
- Test 2: How it was tested
- Test 3: Edge cases covered

## Screenshots
If GUI changes, include screenshots

## Related Issues
- Closes #123
- Related to #456
```

### Review Process

#### Automated Checks
- **CI/CD Pipeline**: GitHub Actions run tests
- **Code Quality**: Linting and formatting checks
- **Type Checking**: MyPy type validation
- **Security**: Basic security scanning

#### Human Review
- **Functionality**: Does it work as intended?
- **Code Quality**: Follows standards?
- **Tests**: Adequate test coverage?
- **Documentation**: Properly documented?
- **Performance**: No performance regressions?

### Merging Process

#### Approval Requirements
- ✅ All automated checks pass
- ✅ At least one maintainer approval
- ✅ No outstanding review comments
- ✅ Tests passing on main branch

#### After Approval
```bash
# 1. Update branch with latest main
git fetch upstream
git rebase upstream/main

# 2. Push updated branch
git push origin feature-branch

# 3. Merge PR (maintainer only)
# PR merged to develop branch

# 4. Delete feature branch
git branch -d feature-branch
```

## Community Guidelines

### Communication

#### GitHub Issues
- **Bug Reports**: Clear description, reproduction steps
- **Feature Requests**: Use case, proposed solution
- **Questions**: Specific, answerable questions
- **Discussions**: Open-ended conversations

#### Code Review
- **Respectful**: Focus on code, not people
- **Constructive**: Suggest improvements, not just criticize
- **Timely**: Review within reasonable timeframe
- **Helpful**: Explain reasoning and alternatives

### Contribution Types

#### Code Contributions
- New features and enhancements
- Bug fixes and improvements
- Performance optimizations
- Security improvements

#### Documentation Contributions
- Tutorial improvements
- API documentation updates
- README enhancements
- Translation work

#### Community Contributions
- Issue triage and organization
- Community support
- Testing and feedback
- Promotion and evangelism

### Recognition

#### Contribution Acknowledgment
- **Contributors List**: Updated in README
- **Release Notes**: Mention significant contributions
- **GitHub Recognition**: Stars, issues, PRs tracked
- **Community Shoutouts**: Regular recognition posts

#### Contributor Levels
- **Contributor**: Submitted PRs, active in community
- **Maintainer**: Core contributor with merge rights
- **Core Contributor**: Significant, ongoing contributions

### Code of Conduct

#### Our Pledge
We are committed to providing a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, sex characteristics, gender identity and expression, level of experience, education, socio-economic status, nationality, personal appearance, race, religion, or sexual identity and orientation.

#### Our Standards
- Demonstrating empathy and kindness
- Being respectful of differing opinions
- Giving and gracefully accepting constructive feedback
- Focusing on what is best for the community
- Showing empathy towards other community members

#### Enforcement
- Violations may result in temporary or permanent bans
- Community leaders moderate discussions
- Report violations to maintainers
- Immediate action on threats or harassment

## Getting Help

### Development Help
- **Issues**: Use GitHub Issues for questions
- **Discussions**: Use GitHub Discussions for conversations
- **Documentation**: Check this contributing guide
- **Examples**: Look at existing code patterns

### Community Support
- **Discord**: Join our development community
- **Forum**: Participate in discussions
- **Mailing List**: Subscribe for updates
- **Social Media**: Follow for news and tips

### Mentorship
- **New Contributors**: Welcomed and supported
- **Code Reviews**: Learning opportunities
- **Pair Programming**: Available for complex tasks
- **Mentorship Program**: Structured guidance available

Thank you for contributing to ChordMaster! Your contributions help make this a better tool for musicians and developers everywhere. 🎵✨