# ChordMaster Setup Guide

This comprehensive guide covers the installation, configuration, and setup of ChordMaster for various environments and use cases.

## System Requirements

### Minimum Requirements
- **Operating System**: Windows 10+, macOS 10.15+, Linux (Ubuntu 18.04+, CentOS 7+)
- **Processor**: 2-core CPU (x86_64 or ARM64)
- **Memory**: 4GB RAM
- **Storage**: 2GB free space
- **Network**: Internet connection for initial setup

### Recommended Requirements
- **Operating System**: Windows 11, macOS 12+, Ubuntu 20.04+
- **Processor**: 4+ core CPU
- **Memory**: 8GB+ RAM
- **Storage**: 10GB+ SSD storage
- **Network**: Broadband internet connection

### Development Requirements
- **Python**: 3.8-3.11
- **Node.js**: 16.0+ (for GUI development)
- **Git**: 2.20+
- **Build Tools**: C++ compiler (for some dependencies)

## Installation Options

### Option 1: PyPI Installation (Recommended)

#### Install ChordMaster
```bash
pip install chordmaster
```

#### Verify Installation
```bash
chordmaster --version
python -c "import chordmaster; print('ChordMaster installed successfully')"
```

#### Install Optional Dependencies
```bash
# For enhanced functionality
pip install matplotlib seaborn

# For GUI support
pip install -r https://raw.githubusercontent.com/your-repo/chordmaster/main/setup/requirements-gui.txt
```

### Option 2: Git Installation (Development)

#### Clone Repository
```bash
git clone https://github.com/your-repo/chordmaster.git
cd chordmaster
```

#### Install Dependencies
```bash
# Core dependencies
pip install -r setup/requirements.txt

# GUI dependencies (optional)
pip install -r setup/requirements-gui.txt

# Development dependencies (optional)
pip install -r setup/requirements-dev.txt
```

#### Install in Development Mode
```bash
pip install -e .
```

#### Verify Installation
```bash
chordmaster --version
python -c "import chordmaster; print(chordmaster.__version__)"
```

### Option 3: Docker Installation

#### Build Docker Image
```bash
docker build -t chordmaster .
```

#### Run Container
```bash
docker run -v $(pwd)/data:/app/data chordmaster --help
```

#### Using Docker Compose (Advanced)
```yaml
# docker-compose.yml
version: '3.8'
services:
  chordmaster:
    build: .
    volumes:
      - ./data:/app/data
      - ./config:/app/config
    ports:
      - "8000:8000"  # API port
      - "3000:3000"  # GUI port
    environment:
      - CHORDMASTER_CONFIG_PATH=/app/config
```

## Configuration Setup

### Initial Configuration

#### Create Configuration Directory
```bash
mkdir -p ~/.chordmaster
cd ~/.chordmaster
```

#### Generate Default Configuration
```bash
chordmaster --create-config
```

#### Configuration Files Created
- `minimal.json`: Basic configuration with essential settings
- `advanced.json`: Comprehensive configuration with all options
- `chord_generator.json`: Chord generation specific settings
- `vectorizer.json`: Vectorization and analysis settings
- `database.json`: Database and storage settings
- `README.md`: Configuration instructions

### Configuration Structure

#### Main Configuration (`advanced.json`)
```json
{
  "system": {
    "version": "2.0.0",
    "log_level": "INFO",
    "data_directory": "./data",
    "temp_directory": "./temp"
  },
  "generation": {
    "default_key": "C",
    "default_mode": "major",
    "default_complexity": 3,
    "default_length": 8,
    "use_extensions": true,
    "enforce_voice_leading": false,
    "randomness_factor": 0.5,
    "tempo_range": [60, 200]
  },
  "vectorization": {
    "vector_type": "composite",
    "dimensions": 128,
    "normalize": true,
    "window_size": 16,
    "hop_length": 8
  },
  "database": {
    "provider": "chromadb",
    "persist_directory": "./vectors",
    "collection_name": "chord_progressions",
    "similarity_threshold": 0.8
  },
  "gui": {
    "theme": "auto",
    "animation_enabled": true,
    "audio_enabled": true,
    "export_formats": ["midi", "json", "csv"]
  },
  "cli": {
    "default_output_format": "json",
    "parallel_jobs": 4,
    "batch_size": 100
  }
}
```

#### Environment Variables
```bash
# Set configuration path
export CHORDMASTER_CONFIG_PATH=~/.chordmaster

# Set log level
export CHORDMASTER_LOG_LEVEL=DEBUG

# Set data directory
export CHORDMASTER_DATA_DIR=./my_data

# Override database path
export CHORDMASTER_DB_PATH=./vectors
```

### Database Setup

#### Initialize Vector Database
```bash
# Create database directory
mkdir -p ./vectors

# Initialize database
chordmaster database --database-path ./vectors --operation init
```

#### Verify Database
```bash
chordmaster database --database-path ./vectors --operation info
```

#### Test Database Operations
```bash
# Generate test progression
chordmaster generate --key C --mode major --length 8 --output-file test.json

# Vectorize and store
chordmaster vectorize --input-file test.json --output-file test_vector.json

# Add to database
chordmaster database --database-path ./vectors --operation add --input-file test_vector.json

# Search database
chordmaster database --database-path ./vectors --operation search --query-vector "$(cat test_vector.json | jq '.vector')" --max-results 5
```

## Environment-Specific Setup

### Windows Setup

#### Prerequisites
- Windows 10 or 11
- Microsoft Visual C++ Build Tools (for some dependencies)

#### Installation Steps
```cmd
# Install Python
winget install Python.Python.3.11

# Install ChordMaster
pip install chordmaster

# Install GUI dependencies
pip install -r setup/requirements-gui.txt
```

#### Configuration
```cmd
# Create configuration directory
mkdir %USERPROFILE%\chordmaster

# Generate configuration
chordmaster --create-config --config-path %USERPROFILE%\chordmaster
```

#### Troubleshooting
- **Long Paths**: Enable long path support in Windows registry
- **Permissions**: Run as administrator if permission errors occur
- **Firewall**: Allow Python through Windows Firewall

### macOS Setup

#### Prerequisites
- macOS 10.15 or later
- Xcode Command Line Tools

#### Installation Steps
```bash
# Install Xcode tools
xcode-select --install

# Install Python (if not already installed)
brew install python@3.11

# Install ChordMaster
pip3 install chordmaster

# Install GUI dependencies
pip3 install -r setup/requirements-gui.txt
```

#### Configuration
```bash
# Create configuration directory
mkdir -p ~/Library/Application\ Support/ChordMaster

# Generate configuration
chordmaster --create-config --config-path ~/Library/Application\ Support/ChordMaster
```

#### Troubleshooting
- **Permission Denied**: Check System Integrity Protection settings
- **Homebrew Issues**: Update Homebrew and reinstall dependencies
- **GUI Issues**: Check Gatekeeper settings for unsigned applications

### Linux Setup

#### Prerequisites
- Ubuntu 18.04+ / CentOS 7+ / Debian 10+
- GCC and development tools

#### Installation Steps
```bash
# Update system
sudo apt update && sudo apt upgrade

# Install Python and pip
sudo apt install python3.11 python3.11-pip python3.11-dev

# Install build dependencies
sudo apt install build-essential

# Install ChordMaster
pip3 install chordmaster

# Install GUI dependencies
pip3 install -r setup/requirements-gui.txt
```

#### Configuration
```bash
# Create configuration directory
mkdir -p ~/.config/chordmaster

# Generate configuration
chordmaster --create-config --config-path ~/.config/chordmaster
```

#### Troubleshooting
- **Missing Dependencies**: Install system packages for music libraries
- **Permission Issues**: Use virtual environments for user installations
- **GUI Dependencies**: Install Node.js for GUI components

## Development Setup

### Development Environment

#### Prerequisites
- Python 3.8-3.11
- Node.js 16+ (for GUI development)
- Git 2.20+
- Virtual environment tool (venv, conda, or virtualenv)

#### Setup Steps
```bash
# Clone repository
git clone https://github.com/your-repo/chordmaster.git
cd chordmaster

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -e .[dev]

# Install GUI dependencies
cd gui/web
npm install
cd ../..
```

#### Development Configuration
```bash
# Set development mode
export CHORDMASTER_DEV_MODE=true

# Enable debug logging
export CHORDMASTER_LOG_LEVEL=DEBUG

# Set development paths
export CHORDMASTER_CONFIG_PATH=./config
export CHORDMASTER_DATA_DIR=./data
```

### Testing Setup

#### Install Test Dependencies
```bash
pip install -r setup/requirements-test.txt
```

#### Run Tests
```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/test_generation.py
pytest tests/test_vectorization.py
pytest tests/test_database.py

# Run with coverage
pytest --cov=chordmaster tests/

# Run GUI tests
cd gui/web
npm test
```

### IDE Configuration

#### VS Code
```json
// .vscode/settings.json
{
  "python.defaultInterpreterPath": "./venv/bin/python",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": true,
  "python.formatting.provider": "black",
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  }
}
```

#### PyCharm
- Configure Python interpreter: `./venv/bin/python`
- Enable Django support: Disabled (ChordMaster is not Django-based)
- Configure test runner: pytest
- Set working directory: Project root

## Validation and Testing

### System Validation

#### Basic Functionality Test
```bash
# Test CLI
chordmaster --version
chordmaster --list-tools

# Test generation
chordmaster generate --key C --mode major --length 4 --output-format text

# Test vectorization
chordmaster vectorize --input-file test.json --output-format json

# Test database
chordmaster database --database-path ./vectors --operation info
```

#### GUI Validation
```bash
# Start GUI development server
cd gui/web
npm run dev

# Verify GUI loads in browser
# Test file upload
# Test parameter controls
# Test export functionality
```

### Performance Testing

#### Benchmark Tests
```bash
# Run performance benchmarks
python benchmarks/benchmark_generation.py
python benchmarks/benchmark_vectorization.py
python benchmarks/benchmark_database.py
```

#### Memory Usage
```bash
# Monitor memory usage during operations
python -m memory_profiler chordmaster generate --key C --mode major --length 32
```

#### Load Testing
```bash
# Simulate multiple concurrent users
python load_tests/load_test_generation.py --users 10 --duration 60
```

## Security Setup

### Secure Configuration
```json
{
  "security": {
    "api_keys_enabled": true,
    "cors_origins": ["http://localhost:3000"],
    "rate_limiting": {
      "requests_per_minute": 60,
      "burst_limit": 10
    }
  }
}
```

### SSL/TLS Configuration
```bash
# For production HTTPS setup
# Configure SSL certificates
# Set up reverse proxy with SSL termination
# Update CORS origins for HTTPS URLs
```

### Firewall Configuration
```bash
# Allow necessary ports (adjust as needed)
sudo ufw allow 3000  # GUI port
sudo ufw allow 8000  # API port
sudo ufw allow 5432  # Database port (if applicable)
```

## Backup and Recovery

### Data Backup
```bash
# Backup configuration
cp -r ~/.chordmaster ./backup/config_backup

# Backup vector database
cp -r ./vectors ./backup/vectors_backup

# Backup generated files
cp -r ./output ./backup/output_backup
```

### Recovery Procedures
```bash
# Restore configuration
cp -r ./backup/config_backup ~/.chordmaster

# Restore database
cp -r ./backup/vectors_backup ./vectors

# Restore output files
cp -r ./backup/output_backup ./output
```

### Automated Backups
```bash
#!/bin/bash
# backup_script.sh

BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup configuration
tar -czf $BACKUP_DIR/config_$TIMESTAMP.tar.gz ~/.chordmaster

# Backup database
tar -czf $BACKUP_DIR/database_$TIMESTAMP.tar.gz ./vectors

# Cleanup old backups (keep last 7 days)
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

## Monitoring Setup

### Logging Configuration
```json
{
  "logging": {
    "level": "INFO",
    "file": "./logs/chordmaster.log",
    "max_size": "10MB",
    "backup_count": 5,
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  }
}
```

### Health Checks
```bash
# System health check script
#!/bin/bash
# health_check.sh

# Check CLI functionality
if chordmaster --version >/dev/null 2>&1; then
  echo "✓ CLI operational"
else
  echo "✗ CLI failed"
fi

# Check database
if chordmaster database --database-path ./vectors --operation info >/dev/null 2>&1; then
  echo "✓ Database operational"
else
  echo "✗ Database failed"
fi

# Check disk space
DISK_USAGE=$(df . | tail -1 | awk '{print $5}' | sed 's/%//')
if [ $DISK_USAGE -lt 90 ]; then
  echo "✓ Disk space OK ($DISK_USAGE%)"
else
  echo "✗ Low disk space ($DISK_USAGE%)"
fi
```

## Production Deployment

### Production Checklist
- [ ] System meets production requirements
- [ ] All dependencies installed and tested
- [ ] Configuration optimized for production
- [ ] Security measures implemented
- [ ] Backup procedures established
- [ ] Monitoring and logging configured
- [ ] Performance benchmarks completed
- [ ] Documentation updated

### Production Configuration
```json
{
  "production": {
    "debug": false,
    "log_level": "WARNING",
    "auto_backup": true,
    "health_check_interval": 300,
    "performance_monitoring": true
  }
}
```

### Deployment Verification
```bash
# Final verification
chordmaster --version
chordmaster database --database-path ./vectors --operation info
chordmaster generate --key C --mode major --length 8 --output-format text
```

This setup guide provides comprehensive instructions for installing, configuring, and deploying ChordMaster in various environments. For troubleshooting specific issues, see the [Troubleshooting Guide](../support/troubleshooting.md).