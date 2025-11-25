"""Application entry point for Demo FastAPI ORM."""

import uvicorn
import sys
from pathlib import Path

# Ensure we can import from root
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

from core.config import settings

# Import the FastAPI app for ASGI server compatibility
from app import app


def main():
    """Run the FastAPI application with uvicorn."""
    # Use import string for reload mode, direct import for production
    if settings.debug:
        # Reload mode requires import string
        uvicorn.run(
            "app:app",  # Import string for reload
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level=settings.log_level.lower(),
            access_log=True,
        )
    else:
        # Production mode - import directly
        import importlib.util

        app_path = root_dir / "app.py"
        spec = importlib.util.spec_from_file_location("app_module", app_path)
        app_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(app_module)
        application = app_module.app

        uvicorn.run(
            application,
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level=settings.log_level.lower(),
            access_log=True,
        )


if __name__ == "__main__":
    main()
