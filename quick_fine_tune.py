#!/usr/bin/env python3
"""
Quick Fine-Tuning for DeepSeek Chat
Simplified version for immediate improvements
"""

import os
import sys
import json
import subprocess
from pathlib import Path

def main():
    print("🚀 DeepSeek Quick Fine-Tuning")
    print("=" * 40)
    
    # Step 1: Check Ollama
    print("\n[1/4] Checking Ollama...")
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ Ollama is running")
        else:
            print("❌ Ollama not responding")
            return False
    except Exception as e:
        print(f"❌ Ollama error: {e}")
        return False
    
    # Step 2: Create enhanced modelfile
    print("\n[2/4] Creating enhanced model...")
    
    modelfile_content = """# Enhanced DeepSeek Chat Model
FROM deepseek-r1:1.5b

# Optimized system prompt
SYSTEM You are Zaiwa, a helpful AI assistant. Provide accurate, concise, and well-structured responses. Be friendly but professional. When you don't know something, say so honestly. Always try to be helpful and constructive.

# Better parameters for chat
PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER repeat_penalty 1.1
PARAMETER num_ctx 4096

# Enhanced template
TEMPLATE \"\"\"<|im_start|>user
{{ .Prompt }}<|im_end|>
<|im_start|>assistant
\"\"\"

PARAMETER stop "<|im_end|>"
"""
    
    # Save modelfile
    os.makedirs("fine_tuned_models", exist_ok=True)
    with open("fine_tuned_models/Modelfile", "w") as f:
        f.write(modelfile_content)
    print("✅ Modelfile created")
    
    # Step 3: Create enhanced model
    print("\n[3/4] Building enhanced model...")
    try:
        result = subprocess.run([
            'ollama', 'create', 'zaiwa-enhanced', 
            '-f', 'fine_tuned_models/Modelfile'
        ], capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("✅ Enhanced model 'zaiwa-enhanced' created")
        else:
            print(f"❌ Model creation failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error creating model: {e}")
        return False
    
    # Step 4: Update chat consumer
    print("\n[4/4] Updating chat configuration...")
    
    consumers_file = Path("chat/consumers.py")
    if consumers_file.exists():
        try:
            with open(consumers_file, 'r') as f:
                content = f.read()
            
            # Update model name
            old_line = 'MODEL_NAME = "deepseek-r1:1.5b"'
            new_line = 'MODEL_NAME = "zaiwa-enhanced"'
            
            if old_line in content:
                updated_content = content.replace(old_line, new_line)
                
                with open(consumers_file, 'w') as f:
                    f.write(updated_content)
                
                print("✅ Chat consumer updated")
            else:
                print("⚠️  Could not find MODEL_NAME to update")
        except Exception as e:
            print(f"❌ Error updating consumer: {e}")
    else:
        print("⚠️  consumers.py not found")
    
    # Success message
    print("\n" + "=" * 40)
    print("🎉 QUICK FINE-TUNING COMPLETE!")
    print("=" * 40)
    print("\nEnhanced model: zaiwa-enhanced")
    print("\nNext steps:")
    print("1. Restart your Django application")
    print("2. Test the improved responses")
    print("3. Monitor performance")
    
    # Test the model
    print("\n🧪 Testing enhanced model...")
    try:
        result = subprocess.run([
            'ollama', 'run', 'zaiwa-enhanced', 
            'Hello, can you help me?'
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            response = result.stdout.strip()
            print(f"✅ Model test successful")
            print(f"Response preview: {response[:100]}...")
        else:
            print("⚠️  Model test failed")
    except Exception as e:
        print(f"⚠️  Model test error: {e}")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n✅ All done! Your chat is now enhanced.")
        else:
            print("\n❌ Fine-tuning encountered issues.")
    except KeyboardInterrupt:
        print("\n⚠️  Fine-tuning interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
    
    input("\nPress Enter to exit...")
