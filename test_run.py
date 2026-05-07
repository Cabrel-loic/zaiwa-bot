#!/usr/bin/env python3

print("🚀 Testing Python execution...")

try:
    import os
    import json
    import subprocess
    from pathlib import Path
    
    print("✅ Imports successful")
    
    # Test basic functionality
    print("📂 Current directory:", os.getcwd())
    
    # Check if files exist
    files_to_check = ["fine_tune_model.py", "data_collector.py"]
    for file in files_to_check:
        if Path(file).exists():
            print(f"✅ {file} exists")
        else:
            print(f"❌ {file} missing")
    
    # Test subprocess
    try:
        result = subprocess.run(['echo', 'test'], capture_output=True, text=True)
        print(f"✅ Subprocess test: {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ Subprocess error: {e}")
    
    print("\n🎯 Running fine-tuning pipeline...")
    
    # Import and run the fine-tuner
    from fine_tune_model import DeepSeekFineTuner
    
    tuner = DeepSeekFineTuner()
    print("✅ FineTuner initialized")
    
    # Run the pipeline
    success = tuner.run_fine_tuning_pipeline()
    
    if success:
        print("\n🎉 Fine-tuning completed successfully!")
    else:
        print("\n❌ Fine-tuning failed")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
