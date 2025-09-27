#!/usr/bin/env python3
"""
ChordMaster CLI Quick Start Script

Quick start script for launching ChordMaster CLI tools with proper configuration.
Provides easy access to command-line functionality with error handling and user guidance.

Usage:
    python quickstart/start_cli.py            # Start interactive CLI
    python quickstart/start_cli.py generate   # Quick generation
    python quickstart/start_cli.py demo       # Run CLI demo
    python quickstart/start_cli.py --help     # Show help
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path
from typing import List, Optional
import traceback

class CLIStarter:
    """CLI starter with configuration and validation."""

    def __init__(self):
        """Initialize CLI starter."""
        self.install_dir = Path(os.getcwd())
        self.cli_dir = self.install_dir / 'chordmaster' / 'cli'
        self.main_cli = self.cli_dir / '__main__.py'

    def check_cli_availability(self) -> bool:
        """Check if CLI components are available."""
        print("🔍 Checking CLI availability...")

        if not self.cli_dir.exists():
            print("❌ CLI directory not found!")
            print("   Please run: python setup/install.py")
            return False

        if not self.main_cli.exists():
            print("❌ Main CLI module not found!")
            print("   Please run: python setup/install_cli.py")
            return False

        print("✅ CLI components available!")
        return True

    def check_dependencies(self) -> bool:
        """Check if CLI dependencies are installed."""
        print("🔍 Checking dependencies...")

        try:
            # Try importing CLI modules
            import importlib.util
            spec = importlib.util.spec_from_file_location("chordmaster_cli", str(self.main_cli))
            if spec is None:
                print("❌ Cannot load CLI module!")
                return False

            module = importlib.util.module_from_spec(spec)
            print("✅ CLI module loads successfully!")
            return True

        except Exception as e:
            print(f"❌ CLI dependency check failed: {e}")
            return False

    def run_cli_command(self, command: List[str]) -> bool:
        """Run CLI command with proper error handling."""
        try:
            print(f"🚀 Running: {' '.join(command)}")
            print("-" * 50)

            # Run the command
            result = subprocess.run(
                [sys.executable, str(self.main_cli)] + command,
                cwd=str(self.install_dir)
            )

            return result.returncode == 0

        except KeyboardInterrupt:
            print("\n⚠️  CLI command interrupted by user.")
            return False
        except Exception as e:
            print(f"❌ Error running CLI command: {e}")
            return False

    def interactive_cli(self) -> bool:
        """Start interactive CLI session."""
        print("\n🖥️  Starting Interactive CLI")
        print("-" * 50)
        print("Type 'help' for available commands or 'exit' to quit.")
        print("Example commands:")
        print("  generate --key C --mode major --length 8")
        print("  batch --count 10 --mode dorian")
        print("  database build --input-dir ./midi_files")
        print("-" * 50)

        try:
            # Start interactive session
            while True:
                try:
                    command = input("chordmaster> ").strip()

                    if not command:
                        continue

                    if command.lower() in ['exit', 'quit', 'q']:
                        print("👋 Goodbye!")
                        break

                    if command.lower() in ['help', 'h', '?']:
                        self.show_quick_help()
                        continue

                    # Split command into arguments
                    args = command.split()

                    # Run the command
                    success = self.run_cli_command(args)
                    if not success:
                        print("❌ Command failed. Type 'help' for available commands.")

                except KeyboardInterrupt:
                    print("\n⚠️  Use 'exit' to quit the CLI.")
                    continue
                except EOFError:
                    print("\n👋 Goodbye!")
                    break

            return True

        except Exception as e:
            print(f"❌ Interactive CLI failed: {e}")
            return False

    def show_quick_help(self):
        """Show quick help for common commands."""
        help_text = """
📋 Quick CLI Help:
─────────────────
Basic Commands:
  generate      Generate chord progressions
  batch         Generate multiple progressions
  database      Manage vector database
  vectorizer    Analyze MIDI files
  config        Configuration management

Common Examples:
  generate --key C --mode major --length 8
  generate --key A --mode minor --use-extensions
  batch --count 20 --complexity 3
  database search --query-file song.mid
  vectorizer analyze --file input.mid

Use 'exit' or 'quit' to exit.
"""
        print(help_text)

    def quick_generation(self) -> bool:
        """Quick chord progression generation demo."""
        print("\n🎼 Quick Generation Demo")
        print("-" * 50)

        # Generate a few sample progressions
        samples = [
            ["--key", "C", "--mode", "major", "--length", "8", "--complexity", "2"],
            ["--key", "A", "--mode", "minor", "--length", "12", "--complexity", "3"],
            ["--key", "G", "--mode", "dorian", "--length", "16", "--complexity", "4", "--use-extensions"]
        ]

        for i, args in enumerate(samples, 1):
            print(f"\n🎵 Sample {i}:")
            success = self.run_cli_command(["generate"] + args)
            if not success:
                print(f"⚠️  Sample {i} failed!")

        print("\n✅ Quick generation demo completed!")
        return True

    def run_demo(self) -> bool:
        """Run comprehensive CLI demo."""
        print("\n🎬 Running CLI Demo")
        print("-" * 50)

        try:
            # Step 1: Show help
            print("\n1️⃣  CLI Help:")
            self.run_cli_command(["--help"])

            # Step 2: Generate sample progressions
            print("\n2️⃣  Generating Sample Progressions:")
            self.quick_generation()

            # Step 3: Show configuration
            print("\n3️⃣  Configuration Information:")
            self.run_cli_command(["config", "--show"])

            # Step 4: Database operations (if available)
            print("\n4️⃣  Database Operations:")
            self.run_cli_command(["database", "--help"])

            print("\n✅ CLI demo completed successfully!")
            return True

        except Exception as e:
            print(f"❌ Demo failed: {e}")
            return False

    def run_cli_tool(self, tool_name: str, args: List[str] = None) -> bool:
        """Run specific CLI tool."""
        if args is None:
            args = []

        command = [tool_name] + args
        return self.run_cli_command(command)


def main():
    """Main entry point for CLI quick start."""
    parser = argparse.ArgumentParser(
        description="ChordMaster CLI Quick Start",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Usage Examples:
  python quickstart/start_cli.py            # Interactive CLI
  python quickstart/start_cli.py generate   # Quick generation demo
  python quickstart/start_cli.py demo       # Full CLI demo
  python quickstart/start_cli.py database   # Database operations
        """
    )

    parser.add_argument(
        'command',
        nargs='?',
        choices=['interactive', 'generate', 'demo', 'database', 'vectorizer', 'config'],
        default='interactive',
        help='CLI command to run (default: interactive)'
    )

    parser.add_argument(
        'args',
        nargs='*',
        help='Additional arguments for the command'
    )

    args = parser.parse_args()

    try:
        # Initialize CLI starter
        starter = CLIStarter()

        # Check prerequisites
        if not starter.check_cli_availability():
            print("\n❌ CLI is not properly installed!")
            print("Please run the installation scripts first:")
            print("  python setup/install.py")
            print("  python setup/install_cli.py")
            return 1

        if not starter.check_dependencies():
            print("\n❌ CLI dependencies are not satisfied!")
            print("Please run: python setup/install.py")
            return 1

        # Run requested command
        if args.command == 'interactive':
            success = starter.interactive_cli()
        elif args.command == 'generate':
            success = starter.quick_generation()
        elif args.command == 'demo':
            success = starter.run_demo()
        else:
            # Run specific tool
            success = starter.run_cli_tool(args.command, args.args)

        if success:
            print("\n✅ CLI operation completed successfully!")
            return 0
        else:
            print("\n❌ CLI operation failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  CLI quick start cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())