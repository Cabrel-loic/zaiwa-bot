print("🚀 Simple test starting...")

import os
import sys

print(f"Python version: {sys.version}")
print(f"Current directory: {os.getcwd()}")

# List files
try:
    files = os.listdir('.')
    print("Files in directory:")
    for f in files:
        if f.endswith('.py'):
            print(f"  - {f}")
except Exception as e:
    print(f"Error listing files: {e}")

print("✅ Test completed successfully!")
