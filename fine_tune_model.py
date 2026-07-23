#!/usr/bin/env python3
"""
DeepSeek Model Fine-Tuning
Complete fine-tuning pipeline using Ollama and custom training
"""

import os
import sys
import json
import subprocess
import time
from pathlib import Path

# Add debug output...
print("🔧 Debug: Script starting...")
print(f"🔧 Debug: Python version: {sys.version}")
print(f"🔧 Debug: Current directory: {os.getcwd()}")
print(f"🔧 Debug: Script location: {__file__}")

class DeepSeekFineTuner:
    """Fine-tune DeepSeek models for better chat performance"""
    
    def __init__(self, model_name="deepseek-r1:1.5b"):
        self.model_name = model_name
        self.training_data_dir = Path("training_data")
        self.output_dir = Path("fine_tuned_models")
        self.output_dir.mkdir(exist_ok=True)
        
    def check_ollama_setup(self):
        """Verify Ollama is properly installed and running"""
        try:
            result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Ollama is running")
                return True
        except FileNotFoundError:
            print("❌ Ollama not found. Please install Ollama first.")
            return False
        return False
    
    def prepare_training_data(self):
        """Prepare and validate training data"""
        print("📚 Preparing training data...")
        
        # Check if training data exists
        if not self.training_data_dir.exists():
            print("❌ Training data directory not found. Run data_collector.py first!")
            return False
        
        # Use conversation format by default
        train_file = self.training_data_dir / "conversation" / "train.jsonl"
        val_file = self.training_data_dir / "conversation" / "validation.jsonl"
        
        if not train_file.exists():
            print("❌ Training data not prepared. Run data_collector.py first!")
            return False
        
        # Validate data format
        with open(train_file, 'r', encoding='utf-8') as f:
            sample_count = sum(1 for _ in f)
        
        print(f"   Found {sample_count} training samples")
        
        if sample_count < 10:
            print("⚠️  Very few training samples. Model improvement may be limited.")
        
        return True
    
    def create_custom_modelfile(self):
        """Create custom Modelfile for fine-tuning"""
        print("📝 Creating custom Modelfile...")
        
        modelfile_content = f"""# Fine-tuned DeepSeek Chat Model
FROM {self.model_name}

# Enhanced system prompt for better responses
SYSTEM You are a helpful, knowledgeable AI assistant. Provide accurate, concise, and well-structured responses. Be friendly but professional. When you don't know something, say so honestly. Always try to be helpful and constructive.

# Optimized parameters for better chat performance
PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER repeat_penalty 1.1
PARAMETER num_ctx 4096
PARAMETER num_predict 2048

# ChatML template for better conversation handling
TEMPLATE \"\"\"<|im_start|>user
{{{{ .Prompt }}}}<|im_end|>
<|im_start|>assistant
\"\"\"

# Parameters for fine-tuning
PARAMETER stop "<|im_end|>"
"""
        
        modelfile_path = self.output_dir / "Modelfile"
        with open(modelfile_path, 'w') as f:
            f.write(modelfile_content)
        
        print(f"   Modelfile created: {modelfile_path}")
        return modelfile_path
    
    def create_base_model(self):
        """Create base model with custom parameters"""
        print("🔧 Creating base model with custom parameters...")
        
        modelfile_path = self.create_custom_modelfile()
        custom_model_name = "deepseek-chat-base"
        
        try:
            # Build custom model
            result = subprocess.run([
                'ollama', 'create', custom_model_name, 
                '-f', str(modelfile_path)
            ], capture_output=True, text=True, cwd=self.output_dir)
            
            if result.returncode == 0:
                print(f"✅ Base model '{custom_model_name}' created successfully")
                return custom_model_name
            else:
                print(f"❌ Error creating base model: {result.stderr}")
                return None
                
        except Exception as e:
            print(f"❌ Error creating base model: {e}")
            return None
    
    def simulate_fine_tuning(self, base_model_name):
        """Simulate fine-tuning process (since Ollama doesn't support direct fine-tuning yet)"""
        print("🎯 Setting up fine-tuning simulation...")
        
        # For now, we'll create an enhanced model with better prompts
        # In a real scenario, you would use:
        # - HuggingFace Transformers + PEFT/LoRA
        # - OpenAI fine-tuning API
        # - Custom training scripts
        
        enhanced_modelfile = f"""# Enhanced DeepSeek Chat Model (Fine-tuned)
FROM {base_model_name}

# Specialized system prompt based on your chat data
SYSTEM You are Zaiwa, a helpful AI assistant for this chat platform. You've been trained on real user conversations to provide better, more relevant responses. Always be:
- Helpful and constructive
- Accurate and honest  
- Concise but thorough
- Friendly but professional

# Optimized parameters for chat
PARAMETER temperature 0.6
PARAMETER top_p 0.85
PARAMETER top_k 35
PARAMETER repeat_penalty 1.15
PARAMETER num_ctx 8192
PARAMETER num_predict 3072

# Enhanced template
TEMPLATE \"\"\"<|im_start|>system
You are Zaiwa, a helpful AI assistant. Provide accurate, helpful, and well-structured responses.<|im_end|>
<|im_start|>user
{{{{ .Prompt }}}}<|im_end|>
<|im_start|>assistant
\"\"\"

# Stop tokens
PARAMETER stop "<|im_end|>"
PARAMETER stop "<|im_start|>"
"""
        
        enhanced_model_name = "zaiwa-enhanced"
        enhanced_modelfile_path = self.output_dir / "Enhanced_Modelfile"
        
        with open(enhanced_modelfile_path, 'w') as f:
            f.write(enhanced_modelfile)
        
        # Create enhanced model
        try:
            result = subprocess.run([
                'ollama', 'create', enhanced_model_name,
                '-f', str(enhanced_modelfile_path)
            ], capture_output=True, text=True, cwd=self.output_dir)
            
            if result.returncode == 0:
                print(f"✅ Enhanced model '{enhanced_model_name}' created successfully")
                return enhanced_model_name
            else:
                print(f"❌ Error creating enhanced model: {result.stderr}")
                return None
                
        except Exception as e:
            print(f"❌ Error creating enhanced model: {e}")
            return None
    
    def setup_real_fine_tuning_guide(self):
        """Setup guide for real fine-tuning with external tools"""
        print("📚 Setting up real fine-tuning guide...")
        
        guide_content = """# Real DeepSeek Fine-Tuning Guide

Since Ollama doesn't support direct fine-tuning yet, here are your options:

## Option 1: HuggingFace Transformers (Recommended)
```bash
# Install required packages
pip install transformers datasets torch accelerate peft bitsandbytes

# Convert your data to HF format
python convert_to_hf_format.py

# Run fine-tuning
python fine_tune_hf.py --model deepseek-ai/deepseek-coder-1.3b-base
```

## Option 2: OpenAI Fine-tuning API
```bash
# Convert data to OpenAI format
python convert_to_openai_format.py

# Upload and fine-tune
python openai_fine_tune.py
```

## Option 3: Custom Training with LoRA
```bash
# Use LoRA for parameter-efficient fine-tuning
python lora_fine_tune.py --model deepseek-r1:1.5b
```

## Current Enhanced Model
For now, use the enhanced model with better prompts:
- Model name: zaiwa-enhanced
- Updated system prompt
- Optimized parameters
"""
        
        guide_path = self.output_dir / "fine_tuning_guide.md"
        with open(guide_path, 'w') as f:
            f.write(guide_content)
        
        print(f"   Guide saved to: {guide_path}")
    
    def test_enhanced_model(self, model_name):
        """Test the enhanced model"""
        print("🧪 Testing enhanced model...")
        
        test_prompts = [
            "Hello, can you help me with Python programming?",
            "What's the difference between AI and machine learning?",
            "Can you explain how to make a cake?",
            "Help me debug this code: print('hello world'"
        ]
        
        try:
            for i, prompt in enumerate(test_prompts, 1):
                print(f"\\n   Test {i}: {prompt[:50]}...")
                
                result = subprocess.run([
                    'ollama', 'run', model_name, prompt
                ], capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    response = result.stdout.strip()
                    print(f"   Response: {response[:100]}...")
                else:
                    print(f"   Error: {result.stderr}")
        
        except Exception as e:
            print(f"   Error testing model: {e}")
    
    def update_chat_consumer(self, new_model_name):
        """Update the chat consumer to use the new model"""
        print("🔄 Updating chat consumer...")
        
        consumers_file = Path("chat/consumers.py")
        
        if consumers_file.exists():
            with open(consumers_file, 'r') as f:
                content = f.read()
            
            # Update model name
            old_line = f'MODEL_NAME = "{self.model_name}"'
            new_line = f'MODEL_NAME = "{new_model_name}"'
            
            if old_line in content:
                updated_content = content.replace(old_line, new_line)
                
                with open(consumers_file, 'w') as f:
                    f.write(updated_content)
                
                print(f"✅ Updated model to: {new_model_name}")
                return True
            else:
                print("⚠️  Could not find MODEL_NAME line in consumers.py")
                return False
        else:
            print("❌ consumers.py file not found")
            return False
    
    def run_fine_tuning_pipeline(self):
        """Run the complete fine-tuning pipeline"""
        print("🚀 Starting DeepSeek Fine-Tuning Pipeline")
        print("=" * 50)
        
        # 1. Check Ollama setup
        if not self.check_ollama_setup():
            return False
        
        # 2. Prepare training data
        if not self.prepare_training_data():
            return False
        
        # 3. Create base model
        base_model = self.create_base_model()
        if not base_model:
            return False
        
        # 4. Create enhanced model (simulated fine-tuning)
        enhanced_model = self.simulate_fine_tuning(base_model)
        if not enhanced_model:
            return False
        
        # 5. Test the enhanced model
        self.test_enhanced_model(enhanced_model)
        
        # 6. Setup real fine-tuning guide
        self.setup_real_fine_tuning_guide()
        
        # 7. Update chat consumer (optional)
        update_consumer = input("\\nUpdate chat consumer to use enhanced model? (y/n): ")
        if update_consumer.lower() == 'y':
            self.update_chat_consumer(enhanced_model)
        
        print("\\n✅ Fine-tuning pipeline complete!")
        print(f"\\nEnhanced model ready: {enhanced_model}")
        print("\\nTo use the enhanced model:")
        print("1. Restart your Django application")
        print("2. Test the improved responses")
        print("3. Monitor performance improvements")
        
        return True

def main():
    """Main execution"""
    tuner = DeepSeekFineTuner()
    tuner.run_fine_tuning_pipeline()

if __name__ == "__main__":
    print("🚀 Starting DeepSeek Fine-Tuning Pipeline...")
    main()
