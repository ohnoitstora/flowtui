"""Top-level runner – allows `python main.py` from the project root."""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from flow_free.main import main

if __name__ == "__main__":
    main()
