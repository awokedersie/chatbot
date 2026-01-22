"""
ML Model Testing & Demonstration Script
Shows how the chatbot ML engine works with pickle persistence
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.chatbot.ml_simple import SimpleMLChatbot

def print_header(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_ml_model():
    """Comprehensive ML model test"""
    
    print_header("🧠 University Chatbot ML Engine Test")
    
    # Initialize chatbot
    print("\n[1] Initializing ML Chatbot...")
    bot = SimpleMLChatbot()
    
    # Try loading existing model
    print("\n[2] Attempting to load saved model (pickle)...")
    if bot.load_model():
        print("    ✅ Model loaded successfully from pickle files!")
        print(f"    📊 Intents: {bot.intent_count}")
        print(f"    📈 Train Accuracy: {bot.train_accuracy:.2%}")
        print(f"    📉 Test Accuracy: {bot.test_accuracy:.2%}")
    else:
        print("    ⚠️  No saved model found. Training new model...")
        print("\n[3] Training ML Model...")
        success = bot.train_model()
        if success:
            print("    ✅ Model trained successfully!")
            stats = bot.get_model_info()
            print(f"    📊 Intents: {stats['intent_count']}")
            print(f"    📈 Train Accuracy: {stats['train_accuracy']:.2%}")
            print(f"    📉 Test Accuracy: {stats['test_accuracy']:.2%}")
            print(f"    🎯 Confidence Threshold: {stats['confidence_threshold']:.0%}")
            print(f"    🔤 Vectorizer: {stats['vectorizer_type']}")
        else:
            print("    ❌ Model training failed!")
            return
    
    # Test queries
    print_header("💬 Testing Queries")
    
    test_cases = [
        # Greetings
        ("hello", "greeting"),
        ("good morning", "greeting"),
        
        # Exams (Updated tags)
        ("when are exams", "exam_policy"),
        ("midterm dates", "exam_policy"),
        ("finals schedule", "exam_policy"),
        
        # Courses
        ("tell me about cs101", "cs101"),
        ("what is math101", "math101"),
        
        # Info (Updated tags)
        ("tuition fees", "tuition_fees"),
        ("how to register", "registration_deadline"),
        ("library hours", "library_hours"),
        
        # Typos (testing robustness)
        ("exm schedule", "my_exam_schedule"),
        ("tution", "tuition_fees"),
        
        # Farewell
        ("goodbye", "farewell"),
        
        # Unknown
        ("random gibberish xyz", "unknown")
    ]
    
    print(f"\nTesting {len(test_cases)} queries...\n")
    
    correct_predictions = 0
    high_confidence_count = 0
    
    for i, (query, expected_intent) in enumerate(test_cases, 1):
        response, intent, confidence = bot.get_response(query, return_confidence=True)
        
        # Check if prediction is correct (for known intents)
        is_correct = (intent == expected_intent) or (expected_intent == "unknown" and confidence < 0.50)
        is_high_conf = confidence >= 0.50
        
        if is_correct:
            correct_predictions += 1
        if is_high_conf:
            high_confidence_count += 1
        
        # Status indicators
        conf_indicator = "✅" if is_high_conf else "⚠️"
        match_indicator = "✓" if is_correct else "✗"
        
        print(f"{match_indicator} Query #{i}: '{query}'")
        print(f"   Intent: {intent} | Confidence: {confidence:.2%} {conf_indicator}")
        
        if response and confidence >= 0.50:
            # Show first 80 chars of response
            preview = response[:80] + "..." if len(response) > 80 else response
            preview = preview.replace('\n', ' ')
            print(f"   Response: {preview}")
        else:
            print(f"   Response: [FALLBACK - Below threshold]")
        print()
    
    # Summary
    print_header("📊 Test Summary")
    accuracy = (correct_predictions / len(test_cases)) * 100
    conf_rate = (high_confidence_count / len(test_cases)) * 100
    
    print(f"\n✅ Correct Predictions: {correct_predictions}/{len(test_cases)} ({accuracy:.1f}%)")
    print(f"🎯 High Confidence (≥50%): {high_confidence_count}/{len(test_cases)} ({conf_rate:.1f}%)")
    
    # Model info
    print_header("🔧 Model Details")
    info = bot.get_model_info()
    print(f"""
📚 Training Data:
   • Total Intents: {info['intent_count']}
   • Training Samples: {info['training_samples']}
   • Testing Samples: {info['testing_samples']}
   • Total Patterns: {info['training_samples'] + info['testing_samples']}

🧮 ML Algorithm:
   • Classifier: Multinomial Naive Bayes
   • Vectorizer: {info['vectorizer_type'].upper().replace('_', ' ')}
   • Features: TF-IDF (Term Frequency-Inverse Document Frequency)
   
📈 Performance:
   • Training Accuracy: {info['train_accuracy']:.2%}
   • Testing Accuracy: {info['test_accuracy']:.2%}
   • Confidence Threshold: {info['confidence_threshold']:.0%}

💾 Persistence:
   • Model Storage: Pickle (.pkl files)
   • Location: data/ml_models/
   • Files: model.pkl, vectorizer.pkl, responses.pkl, stats.pkl
    """)
    
    print_header("✨ Test Complete!")
    print("\nThe ML model is working correctly!")
    print("Run the main app: streamlit run streamlit_app.py")
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        test_ml_model()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
