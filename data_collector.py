#!/usr/bin/env python3
"""
Data Collection for DeepSeek Fine-Tuning
Extract and prepare high-quality training data from your chat database
"""

import os
import json
import sqlite3
from datetime import datetime
from pathlib import Path
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from chat.models import Message, Chat

class ChatDataCollector:
    """Collect and prepare chat data for fine-tuning"""
    
    def __init__(self, output_dir="training_data"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
    def collect_all_data(self):
        """Collect all available chat data"""
        print("📥 Collecting chat data...")
        
        # Get all successful message pairs
        messages = Message.objects.filter(
            response_status='success',
            response__isnull=False
        ).exclude(
            response__exact=''
        ).select_related('chat', 'user')
        
        print(f"   Found {messages.count()} message pairs")
        
        training_data = []
        quality_stats = {
            "total": 0,
            "high_quality": 0,
            "medium_quality": 0, 
            "low_quality": 0
        }
        
        for msg in messages:
            quality_score = self._calculate_quality_score(msg)
            quality_stats["total"] += 1
            
            if quality_score >= 80:
                quality_stats["high_quality"] += 1
                training_data.append({
                    "instruction": msg.message.strip(),
                    "output": msg.response.strip(),
                    "quality_score": quality_score,
                    "metadata": {
                        "response_time": msg.response_time_seconds,
                        "chat_id": msg.chat.id,
                        "timestamp": msg.timestamp.isoformat()
                    }
                })
            elif quality_score >= 60:
                quality_stats["medium_quality"] += 1
            else:
                quality_stats["low_quality"] += 1
        
        print(f"   Quality distribution: {quality_stats}")
        return training_data
    
    def _calculate_quality_score(self, message):
        """Calculate quality score for a message pair"""
        score = 50  # Base score
        
        # Response time factor
        if message.response_time_seconds:
            if message.response_time_seconds < 2:
                score += 20
            elif message.response_time_seconds < 5:
                score += 10
            elif message.response_time_seconds > 15:
                score -= 20
        
        # Response length factor
        response_len = len(message.response.strip())
        if 100 <= response_len <= 1000:
            score += 20
        elif 50 <= response_len < 100:
            score += 10
        elif response_len > 2000:
            score -= 10
        
        # Question quality factor
        question_len = len(message.message.strip())
        if 10 <= question_len <= 500:
            score += 10
        elif question_len < 5:
            score -= 20
        
        # Content quality checks
        response_lower = message.response.lower()
        if any(phrase in response_lower for phrase in [
            "i'm sorry", "i cannot", "as an ai", "i don't know"
        ]):
            score -= 15
        
        if "error" in response_lower or "failed" in response_lower:
            score -= 30
        
        # Bonus for substantive responses
        if any(indicator in message.response for indicator in [
            "step", "first", "second", "finally", "because", "therefore"
        ]):
            score += 10
        
        return max(0, min(100, score))
    
    def create_datasets(self, training_data):
        """Create different dataset formats for fine-tuning"""
        
        print("📊 Creating training datasets...")
        
        # Sort by quality score
        training_data.sort(key=lambda x: x['quality_score'], reverse=True)
        
        # Split into train/val/test (80/10/10)
        total = len(training_data)
        train_end = int(total * 0.8)
        val_end = int(total * 0.9)
        
        splits = {
            "train": training_data[:train_end],
            "validation": training_data[train_end:val_end],
            "test": training_data[val_end:]
        }
        
        # Create different formats
        formats = {
            "conversation": self._format_conversation,
            "instruction": self._format_instruction,
            "chatml": self._format_chatml,
            "alpaca": self._format_alpaca
        }
        
        for format_name, format_func in formats.items():
            format_dir = self.output_dir / format_name
            format_dir.mkdir(exist_ok=True)
            
            for split_name, split_data in splits.items():
                formatted_data = format_func(split_data)
                
                # Save as JSONL
                output_file = format_dir / f"{split_name}.jsonl"
                with open(output_file, 'w', encoding='utf-8') as f:
                    for item in formatted_data:
                        f.write(json.dumps(item, ensure_ascii=False) + '\n')
                
                print(f"   {format_name}/{split_name}: {len(formatted_data)} samples")
        
        return splits
    
    def _format_conversation(self, data):
        """Format for conversation fine-tuning"""
        formatted = []
        for item in data:
            formatted.append({
                "messages": [
                    {"role": "user", "content": item["instruction"]},
                    {"role": "assistant", "content": item["output"]}
                ]
            })
        return formatted
    
    def _format_instruction(self, data):
        """Format for instruction following"""
        formatted = []
        for item in data:
            formatted.append({
                "instruction": item["instruction"],
                "input": "",
                "output": item["output"]
            })
        return formatted
    
    def _format_chatml(self, data):
        """Format for ChatML"""
        formatted = []
        for item in data:
            formatted.append({
                "text": f"<|im_start|>user\n{item['instruction']}<|im_end|>\n<|im_start|>assistant\n{item['output']}<|im_end|>"
            })
        return formatted
    
    def _format_alpaca(self, data):
        """Format for Alpaca-style training"""
        formatted = []
        for item in data:
            formatted.append({
                "instruction": item["instruction"],
                "input": "",
                "output": item["output"]
            })
        return formatted
    
    def generate_analysis_report(self, training_data):
        """Generate analysis report of the training data"""
        
        print("📈 Generating analysis report...")
        
        report = {
            "summary": {
                "total_samples": len(training_data),
                "avg_quality_score": sum(item['quality_score'] for item in training_data) / len(training_data),
                "collection_date": datetime.now().isoformat()
            },
            "quality_distribution": {
                "high_quality (80-100)": len([x for x in training_data if x['quality_score'] >= 80]),
                "medium_quality (60-79)": len([x for x in training_data if 60 <= x['quality_score'] < 80]),
                "low_quality (0-59)": len([x for x in training_data if x['quality_score'] < 60])
            },
            "length_analysis": {
                "avg_question_length": sum(len(x['instruction']) for x in training_data) / len(training_data),
                "avg_answer_length": sum(len(x['output']) for x in training_data) / len(training_data)
            },
            "sample_high_quality": training_data[:5] if training_data else []
        }
        
        # Save report
        report_file = self.output_dir / "analysis_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"   Report saved to {report_file}")
        return report

def main():
    """Main execution function"""
    print("🎯 DeepSeek Chat Data Collection")
    print("=" * 40)
    
    collector = ChatDataCollector()
    
    # Collect data
    training_data = collector.collect_all_data()
    
    if not training_data:
        print("❌ No training data found. Need more chat conversations!")
        return
    
    # Create datasets
    splits = collector.create_datasets(training_data)
    
    # Generate report
    report = collector.generate_analysis_report(training_data)
    
    print("\n✅ Data collection complete!")
    print(f"   Total high-quality samples: {len(training_data)}")
    print(f"   Training data ready in: {collector.output_dir}")
    
    print("\nNext steps:")
    print("1. Review the training data quality")
    print("2. Run fine-tuning: python fine_tune_model.py")
    print("3. Test the fine-tuned model")

if __name__ == "__main__":
    main()
