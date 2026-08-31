"""
HostelFix - Application Launcher Script
Initializes the SQLite database, seeds realistic initial records,
and launches the local web server on http://127.0.0.1:5000.
"""

import sys
import os

# Add current directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from app import app
from database import init_db
from seed_data import seed_database

def main():
    print("=" * 60)
    print("  HostelFix — Smart Campus & Hostel Issue Tracking System")
    print("=" * 60)
    print("Initializing SQLite Database and Seeding Sample Data...")
    init_db()
    seed_database(force=False)
    print("✓ Database ready.")
    print("✓ Starting Flask Server on http://127.0.0.1:5000")
    print("=" * 60)
    print("Open your browser and navigate to: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(host="127.0.0.1", port=5000, debug=True)

if __name__ == "__main__":
    main()
