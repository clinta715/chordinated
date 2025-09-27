#!/usr/bin/env python3
"""
ChordMaster Web Application

FastAPI web application for ChordMaster GUI with comprehensive error handling
and user-friendly error messages with command-line suggestions.
"""

import asyncio
import json
import logging
import os
import sys
import traceback
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict, Any, Optional, List
import socket

from fastapi import FastAPI, HTTPException, Request, File, UploadFile, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from pydantic import BaseModel, Field

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ErrorResponse(BaseModel):
    """Standardized error response format."""
    error: str = Field(..., description="Error message")
    error_code: str = Field(..., description="Error code for programmatic handling")
    suggestions: List[str] = Field(default_factory=list, description="Suggested solutions")
    command_suggestions: List[str] = Field(default_factory=list, description="Command-line suggestions")


class ConfigResponse(BaseModel):
    """Configuration information response."""
    config: Dict[str, Any] = Field(..., description="Current configuration")
    status: str = Field(..., description="Configuration status")


class ErrorHandler:
    """Centralized error handling with command-line suggestions."""

    # Common error patterns and their solutions
    ERROR_SUGGESTIONS = {
        "port_in_use": {
            "suggestions": [
                "The specified port is already in use by another application",
                "Try using a different port or stop the application using the current port"
            ],
            "commands": [
                "python quickstart/start_gui.py --port {available_port}",
                "python quickstart/start_gui.py --port 3000",
                "python quickstart/start_gui.py --port 8081",
                "lsof -ti:{port} | xargs kill -9  # Kill process using the port"
            ]
        },
        "missing_dependencies": {
            "suggestions": [
                "Required Python packages are not installed",
                "Install the missing dependencies and try again"
            ],
            "commands": [
                "python setup/install.py --gui",
                "pip install fastapi uvicorn websockets",
                "python setup/install_gui.py"
            ]
        },
        "config_not_found": {
            "suggestions": [
                "Configuration file is missing or corrupted",
                "Create a new configuration file"
            ],
            "commands": [
                "python setup/create_config.py --type dev",
                "python setup/create_config.py --type prod",
                "python setup/create_config.py --type minimal"
            ]
        },
        "database_error": {
            "suggestions": [
                "Database connection or configuration issue",
                "Check database settings and recreate if necessary"
            ],
            "commands": [
                "python quickstart/start_cli.py database --operation rebuild",
                "python setup/create_config.py --type dev",
                "python setup/init_databases.py"
            ]
        },
        "permission_denied": {
            "suggestions": [
                "Insufficient permissions to access required resources",
                "Check file permissions or run with appropriate privileges"
            ],
            "commands": [
                "chmod -R 755 chordmaster/",
                "sudo python quickstart/start_gui.py",
                "python setup/create_config.py --type dev"
            ]
        },
        "file_not_found": {
            "suggestions": [
                "Required application files are missing",
                "Reinstall or rebuild the application components"
            ],
            "commands": [
                "python setup/install.py --gui",
                "python setup/install_gui.py",
                "npm install  # in chordmaster/gui/web/"
            ]
        }
    }

    @classmethod
    def create_error_response(cls, error_code: str, original_error: str = "", **context) -> ErrorResponse:
        """Create standardized error response with suggestions."""
        if error_code not in cls.ERROR_SUGGESTIONS:
            return ErrorResponse(
                error=f"Unknown error: {original_error}",
                error_code=error_code,
                suggestions=["An unexpected error occurred"],
                command_suggestions=["python quickstart/start_gui.py --help"]
            )

        error_info = cls.ERROR_SUGGESTIONS[error_code]

        # Format command suggestions with context
        command_suggestions = []
        for cmd in error_info["commands"]:
            try:
                formatted_cmd = cmd.format(**context)
                command_suggestions.append(formatted_cmd)
            except KeyError:
                command_suggestions.append(cmd)

        return ErrorResponse(
            error=original_error or error_info["suggestions"][0],
            error_code=error_code,
            suggestions=error_info["suggestions"],
            command_suggestions=command_suggestions
        )


def find_available_port(start_port: int = 8000, max_attempts: int = 100) -> int:
    """Find an available port starting from start_port."""
    port = start_port
    while port < start_port + max_attempts:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.bind(('localhost', port))
                return port
        except OSError:
            port += 1
    return start_port  # Fallback to original port


def get_available_ports(start_port: int = 8000, count: int = 5) -> List[int]:
    """Get a list of available ports."""
    available_ports = []
    port = start_port
    while len(available_ports) < count and port < start_port + 1000:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.bind(('localhost', port))
                available_ports.append(port)
        except OSError:
            pass
        port += 1
    return available_ports


def load_config() -> Dict[str, Any]:
    """Load application configuration with error handling."""
    config_paths = [
        Path("config/gui_config.json"),
        Path("chordmaster_config_dev.json"),
        Path("chordmaster_config_prod.json")
    ]

    for config_path in config_paths:
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    logger.info(f"Loaded configuration from {config_path}")
                    return config
            except Exception as e:
                logger.warning(f"Failed to load config from {config_path}: {e}")
                continue

    # Return default configuration
    return {
        "system": {"name": "ChordMaster", "version": "1.0.0"},
        "gui": {"enabled": True, "host": "localhost", "port": 8000, "debug": False},
        "features": {"core_generation": True, "vector_database": True}
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting ChordMaster Web Application...")
    try:
        # Validate configuration
        config = load_config()
        logger.info(f"Configuration loaded: {config['system']['name']} v{config['system']['version']}")

        # Store config in app state
        app.state.config = config

        # Check available features
        features = config.get('features', {})
        logger.info(f"Available features: {', '.join([k for k, v in features.items() if v])}")

    except Exception as e:
        logger.error(f"Error during startup: {e}")
        logger.error(traceback.format_exc())

    yield

    # Shutdown
    logger.info("Shutting down ChordMaster Web Application...")


# Create FastAPI application
app = FastAPI(
    title="ChordMaster API",
    description="Advanced Chord Progression Generation and Analysis API",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions with helpful suggestions."""
    error_code = "unknown_error"
    error_message = str(exc)

    # Determine error type for better suggestions
    if "address already in use" in error_message.lower() or "port" in error_message.lower():
        error_code = "port_in_use"
        available_ports = get_available_ports(8000, 3)
        context = {"available_port": available_ports[0] if available_ports else 8001}
    elif "no module named" in error_message.lower():
        error_code = "missing_dependencies"
    elif "permission denied" in error_message.lower():
        error_code = "permission_denied"
    elif "config" in error_message.lower() and ("not found" in error_message.lower() or "missing" in error_message.lower()):
        error_code = "config_not_found"
    elif "database" in error_message.lower() or "db" in error_message.lower():
        error_code = "database_error"
    else:
        error_code = "unknown_error"

    error_response = ErrorHandler.create_error_response(error_code, error_message)

    logger.error(f"Unhandled exception: {exc}")
    logger.error(traceback.format_exc())

    return JSONResponse(
        status_code=500,
        content=error_response.model_dump()
    )


# Mount the built frontend files as static files
frontend_dir = Path(__file__).parent / "web" / "dist"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")
    logger.info(f"Serving frontend from {frontend_dir}")
else:
    logger.warning(f"Frontend build directory not found: {frontend_dir}")


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main web interface."""
    try:
        # Try to serve the built frontend first
        frontend_dir = Path(__file__).parent / "web" / "dist"
        index_path = frontend_dir / "index.html"
        
        if index_path.exists():
            return FileResponse(index_path, media_type="text/html")
        
        # Fallback to the old method if built files don't exist
        web_dir = Path(__file__).parent / "web"
        index_path = web_dir / "index.html"

        if not index_path.exists():
            return HTMLResponse("""
            <!DOCTYPE html>
            <html>
            <head><title>ChordMaster</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h1>🎵 ChordMaster</h1>
                <p>Welcome to ChordMaster - Advanced Chord Progression Generation and Analysis</p>
                <p><strong>Web interface not found!</strong></p>
                <p>Please install the GUI components:</p>
                <pre><code>python setup/install_gui.py</code></pre>
                <p><a href="/docs">View API Documentation</a></p>
            </body>
            </html>
            """)

        return FileResponse(index_path, media_type="text/html")

    except Exception as e:
        error_response = ErrorHandler.create_error_response("file_not_found", str(e))
        return JSONResponse(
            status_code=404,
            content=error_response.model_dump()
        )


# Add catch-all route for SPA (Single Page Application) to handle client-side routing
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """Serve frontend files for client-side routing."""
    if full_path.startswith(('api/', 'health', 'docs', 'redoc', 'openapi.json')):
        # Don't intercept API routes
        raise HTTPException(status_code=404, detail="Not found")
    
    # Serve the main index.html for all other routes to allow client-side routing
    try:
        frontend_dir = Path(__file__).parent / "web" / "dist"
        index_path = frontend_dir / "index.html"
        
        if index_path.exists():
            return FileResponse(index_path, media_type="text/html")
        
        # Fallback
        return await root()
    except Exception as e:
        error_response = ErrorHandler.create_error_response("file_not_found", str(e))
        return JSONResponse(
            status_code=404,
            content=error_response.model_dump()
        )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "ChordMaster API"}


@app.get("/config", response_model=ConfigResponse)
async def get_config():
    """Get current configuration."""
    try:
        config = load_config()
        return ConfigResponse(config=config, status="loaded")
    except Exception as e:
        error_response = ErrorHandler.create_error_response("config_not_found", str(e))
        raise HTTPException(
            status_code=500,
            detail=error_response.model_dump()
        )


@app.get("/available-ports")
async def get_available_ports_endpoint():
    """Get list of available ports for suggestions."""
    available_ports = get_available_ports(8000, 10)
    return {
        "available_ports": available_ports,
        "suggestion": f"Try: python quickstart/start_gui.py --port {available_ports[0]}"
    }


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a file for processing."""
    try:
        # Basic file validation
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file selected")

        # Check file extension
        allowed_extensions = {'.mid', '.midi', '.json', '.csv', '.xml'}
        file_ext = Path(file.filename).suffix.lower()

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type: {file_ext}. Allowed: {', '.join(allowed_extensions)}"
            )

        # Process file (placeholder for actual processing)
        return {
            "filename": file.filename,
            "size": len(await file.read()),
            "type": file_ext,
            "status": "uploaded"
        }

    except HTTPException:
        raise
    except Exception as e:
        error_response = ErrorHandler.create_error_response("file_not_found", str(e))
        raise HTTPException(
            status_code=500,
            detail=error_response.model_dump()
        )


@app.get("/error-test/{error_type}")
async def test_error(error_type: str):
    """Test endpoint to simulate different errors for development."""
    if error_type == "port":
        raise Exception("Address already in use: port 8000")
    elif error_type == "dependency":
        raise Exception("No module named 'missing_dependency'")
    elif error_type == "config":
        raise Exception("Configuration file not found")
    elif error_type == "database":
        raise Exception("Database connection failed")
    elif error_type == "permission":
        raise Exception("Permission denied: access to /data")
    else:
        raise Exception("Unknown test error")


def main():
    """Main entry point for running the web application."""
    import argparse

    parser = argparse.ArgumentParser(
        description="ChordMaster Web Application",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m chordmaster.gui.web_app                    # Start on default port (8000)
  python -m chordmaster.gui.web_app --port 3000       # Start on port 3000
  python -m chordmaster.gui.web_app --host 0.0.0.0    # Listen on all interfaces
  python -m chordmaster.gui.web_app --debug           # Enable debug mode
        """
    )

    parser.add_argument(
        "--host",
        default="localhost",
        help="Host to bind to (default: localhost)"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind to (default: 8000)"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode"
    )

    args = parser.parse_args()

    # Check if port is available
    available_port = find_available_port(args.port)
    if available_port != args.port:
        print(f"⚠️  Port {args.port} is in use, using {available_port} instead")
        print("💡 Suggestions:")
        print(f"   • Use a different port: python quickstart/start_gui.py --port {available_port + 1}")
        print(f"   • Or kill the process: lsof -ti:{args.port} | xargs kill -9")
        args.port = available_port

    # Configure logging
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.info("Debug mode enabled")

    print("🚀 Starting ChordMaster Web Application...")
    print(f"   Server: http://{args.host}:{args.port}")
    print(f"   API Docs: http://{args.host}:{args.port}/docs")
    print(f"   Health: http://{args.host}:{args.port}/health")
    print("   Press Ctrl+C to stop")
    # Start server
    uvicorn.run(
        "chordmaster.gui.web_app:app",
        host=args.host,
        port=args.port,
        reload=args.debug,
        log_level="info" if not args.debug else "debug"
    )


if __name__ == "__main__":
    main()