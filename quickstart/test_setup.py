#!/usr/bin/env python3
"""
ChordMaster Setup Verification Script

Comprehensive test script to verify that ChordMaster installation is working correctly.
Tests core functionality, dependencies, database operations, and system components.

Usage:
    python quickstart/test_setup.py           # Run all tests
    python quickstart/test_setup.py --quick   # Quick verification
    python quickstart/test_setup.py --core    # Core functionality only
    python quickstart/test_setup.py --help    # Show help
"""

import argparse
import sys
import os
import time
import traceback
from pathlib import Path
from typing import Dict, Any, List, Optional

class SetupTester:
    """Comprehensive setup testing suite."""

    def __init__(self):
        """Initialize the test suite."""
        self.install_dir = Path(os.getcwd())
        self.test_results: Dict[str, Any] = {}
        self.errors: List[str] = []

    def print_header(self):
        """Print test header."""
        print("=" * 70)
        print("🧪 ChordMaster Setup Verification")
        print("=" * 70)
        print(f"Testing installation at: {self.install_dir}")
        print(f"Python version: {sys.version}")
        print(f"Platform: {sys.platform}")
        print("=" * 70)

    def log_test_result(self, test_name: str, success: bool, details: str = ""):
        """Log test result."""
        self.test_results[test_name] = {
            'success': success,
            'details': details,
            'timestamp': time.time()
        }

        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status} {test_name}")
        if details and not success:
            print(f"        {details}")

    def test_python_dependencies(self) -> bool:
        """Test Python dependencies."""
        print("\n🔍 Testing Python Dependencies")
        print("-" * 40)

        dependencies = [
            ('music21', 'music21'),
            ('chromadb', 'chromadb'),
            ('numpy', 'numpy'),
            ('pathlib', 'pathlib')  # Built-in but test import
        ]

        optional_deps = [
            ('matplotlib', 'matplotlib'),
            ('seaborn', 'seaborn'),
            ('fastapi', 'fastapi'),
            ('uvicorn', 'uvicorn')
        ]

        all_passed = True

        # Test required dependencies
        for name, import_name in dependencies:
            try:
                __import__(import_name)
                self.log_test_result(f"Required dependency: {name}", True)
            except ImportError:
                self.log_test_result(f"Required dependency: {name}", False, "Not installed")
                all_passed = False

        # Test optional dependencies
        for name, import_name in optional_deps:
            try:
                __import__(import_name)
                self.log_test_result(f"Optional dependency: {name}", True)
            except ImportError:
                self.log_test_result(f"Optional dependency: {name}", True, "Not installed (optional)")

        return all_passed

    def test_file_structure(self) -> bool:
        """Test file structure and directories."""
        print("\n📁 Testing File Structure")
        print("-" * 40)

        required_dirs = [
            'setup',
            'quickstart',
            'chordmaster',
            'chordmaster/cli',
            'chordmaster/gui',
            'config',
            'data',
            'logs',
            'docs'
        ]

        required_files = [
            'setup/requirements.txt',
            'setup/install.py',
            'quickstart/start_cli.py',
            'quickstart/start_gui.py',
            'README.md'
        ]

        all_passed = True

        # Test directories
        for dir_name in required_dirs:
            dir_path = self.install_dir / dir_name
            if dir_path.exists():
                self.log_test_result(f"Directory: {dir_name}", True)
            else:
                self.log_test_result(f"Directory: {dir_name}", False, "Missing")
                all_passed = False

        # Test files
        for file_name in required_files:
            file_path = self.install_dir / file_name
            if file_path.exists():
                self.log_test_result(f"File: {file_name}", True)
            else:
                self.log_test_result(f"File: {file_name}", False, "Missing")
                all_passed = False

        return all_passed

    def test_chordmaster_modules(self) -> bool:
        """Test ChordMaster core modules."""
        print("\n🎵 Testing ChordMaster Modules")
        print("-" * 40)

        modules_to_test = [
            'chord_progression_generator',
            'midi_vector_database',
            'midi_vectorizer',
            'batch_generator'
        ]

        all_passed = True

        for module_name in modules_to_test:
            try:
                # Try different import approaches
                success = False

                # Method 1: Direct import
                try:
                    __import__(module_name)
                    success = True
                except ImportError:
                    pass

                # Method 2: As module file
                module_file = self.install_dir / f"{module_name}.py"
                if module_file.exists():
                    success = True

                # Method 3: In chordmaster package
                package_module = self.install_dir / 'chordmaster' / f"{module_name}.py"
                if package_module.exists():
                    success = True

                if success:
                    self.log_test_result(f"Module: {module_name}", True)
                else:
                    self.log_test_result(f"Module: {module_name}", False, "Not found")
                    all_passed = False

            except Exception as e:
                self.log_test_result(f"Module: {module_name}", False, str(e))
                all_passed = False

        return all_passed

    def test_database_initialization(self) -> bool:
        """Test database initialization capability."""
        print("\n💾 Testing Database Initialization")
        print("-" * 40)

        try:
            # Check if database init script exists
            init_script = self.install_dir / 'setup' / 'init_databases.py'
            if init_script.exists():
                self.log_test_result("Database init script", True)
            else:
                self.log_test_result("Database init script", False, "Missing")
                return False

            # Try to import database module
            try:
                import chromadb
                self.log_test_result("ChromaDB import", True)
            except ImportError:
                self.log_test_result("ChromaDB import", False, "Not available")
                return False

            # Test database directory creation
            test_db_dir = self.install_dir / 'data' / 'test_db'
            try:
                test_db_dir.mkdir(parents=True, exist_ok=True)
                self.log_test_result("Database directory creation", True)
            except Exception as e:
                self.log_test_result("Database directory creation", False, str(e))
                return False

            return True

        except Exception as e:
            self.log_test_result("Database initialization test", False, str(e))
            return False

    def test_configuration_system(self) -> bool:
        """Test configuration system."""
        print("\n⚙️  Testing Configuration System")
        print("-" * 40)

        try:
            # Test config directory
            config_dir = self.install_dir / 'config'
            if config_dir.exists():
                self.log_test_result("Config directory", True)
            else:
                config_dir.mkdir(exist_ok=True)
                self.log_test_result("Config directory", True)

            # Test setup script
            setup_script = self.install_dir / 'setup' / 'setup.py'
            if setup_script.exists():
                self.log_test_result("Setup script", True)
            else:
                self.log_test_result("Setup script", False, "Missing")
                return False

            # Test configuration script
            config_script = self.install_dir / 'setup' / 'configure.py'
            if config_script.exists():
                self.log_test_result("Configuration script", True)
            else:
                self.log_test_result("Configuration script", False, "Missing")
                return False

            return True

        except Exception as e:
            self.log_test_result("Configuration system test", False, str(e))
            return False

    def test_gui_components(self) -> bool:
        """Test GUI components."""
        print("\n🎨 Testing GUI Components")
        print("-" * 40)

        gui_dir = self.install_dir / 'chordmaster' / 'gui'
        web_dir = gui_dir / 'web'

        # Test GUI directory structure
        if gui_dir.exists():
            self.log_test_result("GUI directory", True)
        else:
            self.log_test_result("GUI directory", False, "Missing")
            return False

        # Test web components
        if web_dir.exists():
            self.log_test_result("Web components", True)
        else:
            self.log_test_result("Web components", False, "Missing")
            return False

        # Test package.json
        package_json = web_dir / 'package.json'
        if package_json.exists():
            self.log_test_result("React package.json", True)
        else:
            self.log_test_result("React package.json", False, "Missing")

        # Test basic files
        basic_files = ['index.html', 'App.jsx', 'package.json']
        for file_name in basic_files:
            file_path = web_dir / file_name
            if file_path.exists():
                self.log_test_result(f"Web file: {file_name}", True)
            else:
                self.log_test_result(f"Web file: {file_name}", False, "Missing")

        return True

    def test_cli_tools(self) -> bool:
        """Test CLI tools."""
        print("\n🖥️  Testing CLI Tools")
        print("-" * 40)

        cli_dir = self.install_dir / 'chordmaster' / 'cli'

        # Test CLI directory
        if cli_dir.exists():
            self.log_test_result("CLI directory", True)
        else:
            self.log_test_result("CLI directory", False, "Missing")
            return False

        # Test main CLI module
        main_cli = cli_dir / '__main__.py'
        if main_cli.exists():
            self.log_test_result("CLI main module", True)
        else:
            self.log_test_result("CLI main module", False, "Missing")
            return False

        # Test CLI tools
        cli_tools = ['base.py', 'tools']
        for tool in cli_tools:
            tool_path = cli_dir / tool
            if tool_path.exists():
                self.log_test_result(f"CLI component: {tool}", True)
            else:
                self.log_test_result(f"CLI component: {tool}", False, "Missing")

        return True

    def test_quickstart_scripts(self) -> bool:
        """Test quickstart scripts."""
        print("\n🚀 Testing Quick Start Scripts")
        print("-" * 40)

        quickstart_dir = self.install_dir / 'quickstart'

        # Test directory
        if quickstart_dir.exists():
            self.log_test_result("Quickstart directory", True)
        else:
            self.log_test_result("Quickstart directory", False, "Missing")
            return False

        # Test scripts
        scripts = ['start_cli.py', 'start_gui.py', 'demo.py', 'test_setup.py']
        for script in scripts:
            script_path = quickstart_dir / script
            if script_path.exists():
                self.log_test_result(f"Quickstart script: {script}", True)
            else:
                self.log_test_result(f"Quickstart script: {script}", False, "Missing")

        return True

    def test_sample_data_creation(self) -> bool:
        """Test sample data creation."""
        print("\n📊 Testing Sample Data Creation")
        print("-" * 40)

        try:
            # Try to create sample data directory
            sample_dir = self.install_dir / 'data' / 'samples'
            sample_dir.mkdir(parents=True, exist_ok=True)

            # Test if we can write files
            test_file = sample_dir / 'test_sample.txt'
            test_file.write_text('Test sample data')
            test_file.unlink()  # Clean up

            self.log_test_result("Sample data directory", True)
            return True

        except Exception as e:
            self.log_test_result("Sample data directory", False, str(e))
            return False

    def test_documentation(self) -> bool:
        """Test documentation availability."""
        print("\n📖 Testing Documentation")
        print("-" * 40)

        docs_dir = self.install_dir / 'docs'

        # Test docs directory
        if docs_dir.exists():
            self.log_test_result("Documentation directory", True)
        else:
            self.log_test_result("Documentation directory", False, "Missing")
            return False

        # Test key documentation files
        doc_files = ['README.md', 'docs/README.md', 'docs/api.md', 'docs/user_guide.md']
        for doc_file in doc_files:
            file_path = self.install_dir / doc_file
            if file_path.exists():
                self.log_test_result(f"Documentation: {doc_file}", True)
            else:
                self.log_test_result(f"Documentation: {doc_file}", False, "Missing")

        return True

    def run_quick_test(self) -> bool:
        """Run quick verification test."""
        print("\n⚡ Quick Verification")
        print("-" * 40)

        tests = [
            self.test_file_structure,
            self.test_chordmaster_modules,
            self.test_configuration_system
        ]

        results = []
        for test in tests:
            try:
                results.append(test())
            except Exception as e:
                print(f"   ❌ {test.__name__} failed: {e}")
                results.append(False)

        return all(results)

    def run_core_test(self) -> bool:
        """Run core functionality test."""
        print("\n🔧 Core Functionality Test")
        print("-" * 40)

        tests = [
            self.test_python_dependencies,
            self.test_file_structure,
            self.test_chordmaster_modules,
            self.test_configuration_system,
            self.test_database_initialization,
            self.test_sample_data_creation
        ]

        results = []
        for test in tests:
            try:
                results.append(test())
            except Exception as e:
                print(f"   ❌ {test.__name__} failed: {e}")
                results.append(False)

        return all(results)

    def run_full_test(self) -> bool:
        """Run comprehensive full test."""
        print("\n🧪 Comprehensive Test Suite")
        print("-" * 40)

        tests = [
            self.test_python_dependencies,
            self.test_file_structure,
            self.test_chordmaster_modules,
            self.test_configuration_system,
            self.test_database_initialization,
            self.test_gui_components,
            self.test_cli_tools,
            self.test_quickstart_scripts,
            self.test_sample_data_creation,
            self.test_documentation
        ]

        results = []
        for test in tests:
            try:
                results.append(test())
            except Exception as e:
                print(f"   ❌ {test.__name__} failed: {e}")
                results.append(False)

        return all(results)

    def print_test_summary(self):
        """Print comprehensive test summary."""
        print("\n" + "=" * 70)
        print("📋 Test Summary")
        print("=" * 70)

        # Count results
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result['success'])
        failed_tests = total_tests - passed_tests

        # Overall status
        if failed_tests == 0:
            print("🎉 ALL TESTS PASSED!")
        else:
            print(f"⚠️  {failed_tests}/{total_tests} tests failed")

        print(f"   Total: {total_tests}")
        print(f"   Passed: {passed_tests}")
        print(f"   Failed: {failed_tests}")

        # Detailed results
        print("\n📊 Detailed Results:")
        for test_name, result in self.test_results.items():
            status = "✅" if result['success'] else "❌"
            print(f"   {status} {test_name}")

        # Show errors if any
        if self.errors:
            print("\n❌ Errors Encountered:")
            for error in self.errors:
                print(f"   • {error}")

        # Recommendations
        print("\n💡 Recommendations:")
        if failed_tests == 0:
            print("   ✅ Your ChordMaster installation is ready to use!")
            print("   🚀 Try: python quickstart/demo.py")
            print("   🎼 Generate: python quickstart/start_cli.py generate")
            print("   🎨 GUI: python quickstart/start_gui.py")
        else:
            print("   📦 Install dependencies: python setup/install.py")
            print("   ⚙️  Configure system: python setup/setup.py")
            print("   🗄️  Initialize database: python setup/init_databases.py")

        print("\n" + "=" * 70)


def main():
    """Main entry point for setup testing."""
    parser = argparse.ArgumentParser(
        description="ChordMaster Setup Verification",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Test Modes:
  full          Comprehensive test of all components
  quick         Quick verification of essential components
  core          Test core functionality only

Examples:
  python quickstart/test_setup.py           # Full test suite
  python quickstart/test_setup.py --quick   # Quick verification
  python quickstart/test_setup.py --core    # Core functionality
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        choices=['full', 'quick', 'core'],
        default='full',
        help='Test mode to run (default: full)'
    )

    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Verbose output with detailed information'
    )

    args = parser.parse_args()

    try:
        # Initialize tester
        tester = SetupTester()

        # Print header
        tester.print_header()

        # Run requested test mode
        if args.mode == 'quick':
            success = tester.run_quick_test()
        elif args.mode == 'core':
            success = tester.run_core_test()
        else:  # full
            success = tester.run_full_test()

        # Print summary
        tester.print_test_summary()

        if success:
            print("\n✅ Setup verification completed successfully!")
            return 0
        else:
            print("\n❌ Setup verification found issues!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  Setup testing cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Setup testing failed with error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())