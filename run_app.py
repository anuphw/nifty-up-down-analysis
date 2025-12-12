#!/usr/bin/env python3
"""Script to run the FastHTML web application without data pulling."""

from main import app

if __name__ == "__main__":
    print("🚀 Starting Nifty Analysis application...")
    print("📊 Note: Run 'uv run pull-data' first to ensure historical data is cached")
    print("🌐 Access the application at: http://localhost:5001")
    print("💡 Press Ctrl+C to stop the server")

    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5001, log_level="info")