#!/usr/bin/env python3
"""
ChordMaster GUI Quick Start Script

Quick start script for launching the ChordMaster web GUI with proper configuration.
Provides easy access to the web interface with error handling and user guidance.

Usage:
    python quickstart/start_gui.py            # Start GUI server
    python quickstart/start_gui.py --dev      # Development mode
    python quickstart/start_gui.py --demo     # Demo mode
    python quickstart/start_gui.py --help     # Show help
"""

import argparse
import subprocess
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional
import traceback
import socket
import webbrowser
import time
import threading

class GUIStarter:
    """GUI starter with configuration and validation."""

    def __init__(self):
        """Initialize GUI starter."""
        self.install_dir = Path(os.getcwd())
        self.gui_dir = self.install_dir / 'chordmaster' / 'gui'
        self.web_dir = self.gui_dir / 'web'
        self.config_dir = self.install_dir / 'config'

    def check_gui_availability(self) -> bool:
        """Check if GUI components are available."""
        print("🔍 Checking GUI availability...")

        if not self.gui_dir.exists():
            print("❌ GUI directory not found!")
            print("   Please run: python setup/install.py --gui")
            return False

        if not self.web_dir.exists():
            print("❌ Web GUI directory not found!")
            print("   Please run: python setup/install_gui.py")
            return False

        print("✅ GUI components available!")
        return True

    def check_dependencies(self) -> bool:
        """Check if GUI dependencies are installed."""
        print("🔍 Checking GUI dependencies...")

        # Check Python dependencies
        python_deps = ['fastapi', 'uvicorn', 'websockets']
        missing_python = []

        for dep in python_deps:
            try:
                __import__(dep)
                print(f"   ✅ {dep}")
            except ImportError:
                missing_python.append(dep)
                print(f"   ❌ {dep}")

        if missing_python:
            print(f"\n❌ Missing Python dependencies: {', '.join(missing_python)}")
            print("   Please run: python setup/install.py --gui")
            return False

        # Check Node.js dependencies
        package_json = self.web_dir / 'package.json'
        if package_json.exists():
            print("   ✅ React components available")
        else:
            print("   ⚠️  React components not found")
            print("   Please run: python setup/install_gui.py")

        print("✅ GUI dependencies check completed!")
        return True

    def find_available_port(self, start_port: int = 8000) -> int:
        """Find an available port starting from start_port."""
        port = start_port
        while port < start_port + 1000:  # Try up to 1000 ports
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                if sock.connect_ex(('localhost', port)) != 0:
                    return port
            port += 1
        return start_port  # Fallback to original port

    def start_gui_server(self, mode: str = 'production', port: Optional[int] = None) -> bool:
        """Start the GUI server."""
        print(f"\n🚀 Starting GUI Server ({mode} mode)")
        print("-" * 50)

        try:
            # Determine port
            if port is None:
                config_file = self.config_dir / 'gui_config.json'
                if config_file.exists():
                    import json
                    with open(config_file, 'r') as f:
                        config = json.load(f)
                    port = config.get('gui', {}).get('port', 8000)
                else:
                    port = 8000

            # Find available port if specified port is in use
            available_port = self.find_available_port(port)
            if available_port != port:
                print(f"   Port {port} in use, using {available_port}")
                port = available_port

            # Start FastAPI server
            print(f"   Starting server on http://localhost:{port}")
            print("   Press Ctrl+C to stop the server")

            # Set environment variables for development
            env = os.environ.copy()
            if mode == 'development':
                env['CHORDMASTER_ENV'] = 'development'
                env['CHORDMASTER_DEBUG'] = 'true'

            # Start the server
            server_process = subprocess.Popen([
                sys.executable, '-m', 'uvicorn',
                'chordmaster.gui.web_app:app',
                '--host', '0.0.0.0',
                '--port', str(port),
                '--reload' if mode == 'development' else '--no-reload'
            ], env=env, cwd=str(self.install_dir))

            # Wait a moment for server to start
            time.sleep(2)

            # Check if server started successfully
            if server_process.poll() is not None:
                print("❌ Failed to start GUI server!")
                return False

            # Open browser
            def open_browser():
                time.sleep(1)
                try:
                    webbrowser.open(f'http://localhost:{port}')
                    print(f"   🌐 Opened browser: http://localhost:{port}")
                except Exception:
                    print(f"   💡 Open your browser and navigate to: http://localhost:{port}")

            browser_thread = threading.Thread(target=open_browser, daemon=True)
            browser_thread.start()

            # Wait for server process
            try:
                server_process.wait()
            except KeyboardInterrupt:
                print("\n⚠️  Stopping GUI server...")
                server_process.terminate()
                server_process.wait()
                print("✅ GUI server stopped.")

            return True

        except FileNotFoundError:
            print("❌ uvicorn not found. Please install GUI dependencies.")
            print("   Run: python setup/install.py --gui")
            return False
        except Exception as e:
            print(f"❌ Error starting GUI server: {e}")
            traceback.print_exc()
            return False

    def start_react_dev_server(self) -> bool:
        """Start React development server."""
        print("\n⚛️  Starting React Development Server")
        print("-" * 50)

        try:
            # Check if Node.js is available
            npm_available = subprocess.run(
                ['npm', '--version'],
                capture_output=True, text=True, check=True
            )

            print(f"   Node.js version: {npm_available.stdout.strip()}")

            # Check if package.json exists
            package_json = self.web_dir / 'package.json'
            if not package_json.exists():
                print("❌ React package.json not found!")
                print("   Please run: python setup/install_gui.py")
                return False

            print(f"   Starting React dev server...")
            print("   Press Ctrl+C to stop the server")

            # Start React development server
            result = subprocess.run([
                'npm', 'start'
            ], cwd=str(self.web_dir))

            return result.returncode == 0

        except FileNotFoundError:
            print("❌ npm not found. Please install Node.js.")
            print("   Visit: https://nodejs.org/")
            return False
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to start React dev server: {e}")
            return False
        except Exception as e:
            print(f"❌ Error starting React dev server: {e}")
            return False

    def run_gui_demo(self) -> bool:
        """Run GUI demo with sample data."""
        print("\n🎬 Running GUI Demo")
        print("-" * 50)

        try:
            # Step 1: Check if demo configuration exists
            demo_config = self.config_dir / 'gui_config_demo.json'
            if not demo_config.exists():
                print("   Creating demo configuration...")
                demo_config_content = {
                    "gui": {
                        "enabled": True,
                        "host": "localhost",
                        "port": 8080,
                        "debug": False,
                        "reload": False,
                        "demo_mode": True
                    },
                    "demo": {
                        "welcome_message": "Welcome to ChordMaster Demo!",
                        "sample_data_loaded": True,
                        "show_tips": True,
                        "auto_generate_samples": True
                    }
                }

                import json
                with open(demo_config, 'w') as f:
                    json.dump(demo_config_content, f, indent=2)

            # Step 2: Start server with demo config
            print("   Starting demo server...")
            success = self.start_gui_server('production', 8080)

            if success:
                print("\n✅ GUI demo completed!")
                print("💡 Demo features:")
                print("   • Sample chord progressions")
                print("   • Interactive generation")
                print("   • MIDI file analysis")
                print("   • Vector similarity search")

            return success

        except Exception as e:
            print(f"❌ Demo failed: {e}")
            return False

    def show_gui_info(self) -> bool:
        """Show GUI information and status."""
        print("\n📋 GUI Information")
        print("-" * 50)

        try:
            # Check configuration
            config_file = self.config_dir / 'gui_config.json'
            if config_file.exists():
                import json
                with open(config_file, 'r') as f:
                    config = json.load(f)

                gui_config = config.get('gui', {})
                print("   Current Configuration:")
                print(f"     Host: {gui_config.get('host', 'localhost')}")
                print(f"     Port: {gui_config.get('port', 8000)}")
                print(f"     Debug: {gui_config.get('debug', False)}")
                print(f"     Reload: {gui_config.get('reload', False)}")
            else:
                print("   No GUI configuration found")
                print("   Run: python setup/create_config.py --type demo")

            # Check available features
            print("\n   Available Features:")
            features = [
                ('Web Interface', self.web_dir.exists()),
                ('API Endpoints', True),  # Basic FastAPI
                ('File Upload', True),
                ('MIDI Analysis', True),
                ('Vector Search', True),
                ('Batch Processing', True)
            ]

            for feature, available in features:
                status = "✅" if available else "❌"
                print(f"     {status} {feature}")

            # Show URLs
            print("\n   Access URLs:")
            print("     Main Interface: http://localhost:8000")
            print("     API Documentation: http://localhost:8000/docs")
            print("     Alternative Docs: http://localhost:8000/redoc")

            return True

        except Exception as e:
            print(f"❌ Error showing GUI info: {e}")
            return False

    def run_setup_checks(self) -> bool:
        """Run setup checks for GUI."""
        print("\n🔍 Running GUI Setup Checks")
        print("-" * 50)

        checks = []

        # Check directories
        checks.append(("GUI Directory", self.gui_dir.exists()))
        checks.append(("Web Directory", self.web_dir.exists()))
        checks.append(("Config Directory", self.config_dir.exists()))

        # Check files
        if self.web_dir.exists():
            package_json = self.web_dir / 'package.json'
            index_html = self.web_dir / 'index.html'
            app_jsx = self.web_dir / 'App.jsx'

            checks.append(("Package.json", package_json.exists()))
            checks.append(("Index.html", index_html.exists()))
            checks.append(("App.jsx", app_jsx.exists()))

        # Check Python modules
        try:
            import fastapi
            checks.append(("FastAPI", True))
        except ImportError:
            checks.append(("FastAPI", False))

        try:
            import uvicorn
            checks.append(("Uvicorn", True))
        except ImportError:
            checks.append(("Uvicorn", False))

        # Report results
        all_passed = True
        for check_name, passed in checks:
            status = "✅" if passed else "❌"
            print(f"   {status} {check_name}")
            if not passed:
                all_passed = False

        if all_passed:
            print("✅ All setup checks passed!")
        else:
            print("⚠️  Some setup checks failed. Run: python setup/install_gui.py")

        return all_passed


def main():
    """Main entry point for GUI quick start."""
    parser = argparse.ArgumentParser(
        description="ChordMaster GUI Quick Start",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Usage Examples:
  python quickstart/start_gui.py            # Start GUI server
  python quickstart/start_gui.py --dev      # Development mode
  python quickstart/start_gui.py --demo     # Demo mode
  python quickstart/start_gui.py --info     # Show GUI information
        """
    )

    parser.add_argument(
        'mode',
        nargs='?',
        choices=['start', 'dev', 'demo', 'info', 'setup'],
        default='start',
        help='GUI mode to run (default: start)'
    )

    parser.add_argument(
        '--port',
        type=int,
        help='Port number for GUI server'
    )

    parser.add_argument(
        '--host',
        help='Host address for GUI server'
    )

    args = parser.parse_args()

    try:
        # Initialize GUI starter
        starter = GUIStarter()

        # Check prerequisites
        if not starter.check_gui_availability():
            print("\n❌ GUI is not properly installed!")
            print("Please run the installation scripts first:")
            print("  python setup/install.py --gui")
            print("  python setup/install_gui.py")
            return 1

        if not starter.check_dependencies():
            print("\n❌ GUI dependencies are not satisfied!")
            print("Please run: python setup/install.py --gui")
            return 1

        # Run requested mode
        if args.mode == 'start':
            success = starter.start_gui_server('production', args.port)
        elif args.mode == 'dev':
            success = starter.start_react_dev_server()
        elif args.mode == 'demo':
            success = starter.run_gui_demo()
        elif args.mode == 'info':
            success = starter.show_gui_info()
        elif args.mode == 'setup':
            success = starter.run_setup_checks()

        if success:
            print("\n✅ GUI operation completed successfully!")
            return 0
        else:
            print("\n❌ GUI operation failed!")
            return 1

    except KeyboardInterrupt:
        print("\n\n⚠️  GUI quick start cancelled by user.")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())