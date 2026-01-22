"""
ML-Powered Query Understanding System
University Chatbot - Intent Classification Engine

Features:
- TF-IDF Vectorization with character n-grams (typo-resistant)
- Multinomial Naive Bayes classifier
- 80/20 train-test split with stratification
- Confidence threshold (50%) for response filtering
- Text preprocessing with lemmatization
- Automatic model persistence
"""

import json
import pickle
import numpy as np
import re
from pathlib import Path
from datetime import datetime
import random

# ML Libraries
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import SGDClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

# NLP Libraries
import nltk
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/wordnet')
except:
    nltk.download('punkt', quiet=True)
    nltk.download('wordnet', quiet=True)

from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize


class TextPreprocessor:
    """
    Text preprocessing pipeline for query understanding.
    
    Steps:
    1. Lowercase conversion
    2. Remove punctuation and special characters
    3. Remove extra whitespace
    4. Lemmatization (reduce words to base form)
    """
    
    def __init__(self, use_lemmatization=True):
        self.use_lemmatization = use_lemmatization
        if use_lemmatization:
            self.lemmatizer = WordNetLemmatizer()
    
    def clean_text(self, text):
        """
        Basic text cleaning:
        - Lowercase
        - Remove punctuation
        - Remove extra spaces
        """
        # Lowercase
        text = text.lower()
        
        # Remove punctuation (keep alphanumeric and spaces)
        text = re.sub(r'[^\w\s]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def lemmatize_text(self, text):
        """
        Reduce words to base form:
        'running' → 'run', 'exams' → 'exam'
        """
        if not self.use_lemmatization:
            return text
        
        try:
            tokens = word_tokenize(text)
            lemmatized = [self.lemmatizer.lemmatize(token) for token in tokens]
            return ' '.join(lemmatized)
        except:
            return text
    
    def preprocess(self, text):
        """Full preprocessing pipeline"""
        text = self.clean_text(text)
        text = self.lemmatize_text(text)
        return text


class SimpleMLChatbot:
    """
    AI Chatbot with ML-Powered Query Understanding
    
    Uses TF-IDF vectorization + classifier for intent detection.
    Features:
    - 80/20 train-test split
    - Character n-grams for typo tolerance
    - Confidence threshold filtering
    - Automatic model persistence
    """
    
    # Configuration
    CONFIDENCE_THRESHOLD = 0.50  # 50% minimum confidence as per requirements
    USE_CHAR_NGRAMS = True       # Use character-level features (better for typos)
    
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.responses = {}
        self.model_trained = False
        self.preprocessor = TextPreprocessor(use_lemmatization=True)
        
        # Training statistics
        self.train_accuracy = 0.0
        self.test_accuracy = 0.0
        self.training_samples = 0
        self.testing_samples = 0
        self.intent_count = 0
        
        # Initialize vectorizer
        self._init_vectorizer()
    
    def _init_vectorizer(self):
        """
        Initialize TF-IDF Vectorizer
        
        Two modes:
        1. Character n-grams (default): Better for handling typos
           'exam' → ['ex', 'xa', 'am', 'exa', 'xam', 'exam']
           
        2. Word n-grams: Better for exact matching
           'my exam schedule' → ['my', 'exam', 'schedule', 'my exam', 'exam schedule']
        """
        if self.USE_CHAR_NGRAMS:
            # Character-level vectorizer (typo-resistant)
            self.vectorizer = TfidfVectorizer(
                analyzer='char_wb',      # Character-level with word boundaries
                ngram_range=(2, 4),      # 2-4 character chunks
                min_df=1,                # Minimum document frequency
                max_features=3000,       # Vocabulary size limit
                lowercase=True
            )
        else:
            # Word-level vectorizer (traditional)
            self.vectorizer = TfidfVectorizer(
                analyzer='word',
                ngram_range=(1, 2),      # Unigrams and bigrams
                min_df=1,
                max_features=2000,
                lowercase=True,
                stop_words=None          # Keep stop words for intent detection
            )
    
    def load_dataset(self):
        """Load ML training dataset from JSON file"""
        data_path = Path(__file__).parent.parent.parent / 'data' / 'ml_intents.json'
        
        if not data_path.exists():
            # Create default dataset if not exists
            default_data = {
                "intents": [
                    {
                        "tag": "greeting",
                        "patterns": ["hello", "hi", "hey", "good morning", "good afternoon"],
                        "responses": ["Hello! How can I help you today?", "Hi there! What can I do for you?"]
                    },
                    {
                        "tag": "farewell",
                        "patterns": ["bye", "goodbye", "see you", "take care"],
                        "responses": ["Goodbye! Have a great day!", "See you later!"]
                    },
                    {
                        "tag": "thanks",
                        "patterns": ["thank you", "thanks", "thank you very much"],
                        "responses": ["You're welcome!", "Happy to help!", "My pleasure!"]
                    },
                    {
                        "tag": "help",
                        "patterns": ["help", "what can you do", "how can you help"],
                        "responses": ["I can help with university information like exams, courses, departments, and more!"]
                    }
                ]
            }
            
            data_path.parent.mkdir(parents=True, exist_ok=True)
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(default_data, f, indent=2, ensure_ascii=False)
            print(f"[*] Created default ML dataset at {data_path}")
        
        with open(data_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return data.get('intents', [])
    
    def train_model(self):
        """
        Train ML model with strict 80/20 train-test split.
        
        Pipeline:
        1. Load intents from JSON
        2. Extract patterns and labels
        3. Preprocess text
        4. Split into train (80%) and test (20%)
        5. Vectorize using TF-IDF
        6. Train classifier
        7. Evaluate accuracy
        8. Save model
        """
        print("[*] Training ML model (Strict 80/20 Split)...")
        
        try:
            # 1. Load dataset
            intents = self.load_dataset()
            
            if not intents:
                print("[!] No intents found in dataset")
                return False
            
            # 2. Extract patterns and labels
            patterns = []
            labels = []
            self.responses = {}
            
            for intent in intents:
                tag = intent['tag']
                self.responses[tag] = intent.get('responses', [])
                
                for pattern in intent.get('patterns', []):
                    # 3. Preprocess each pattern
                    processed = self.preprocessor.preprocess(pattern)
                    if processed:  # Skip empty patterns
                        patterns.append(processed)
                        labels.append(tag)
            
            self.intent_count = len(self.responses)
            
            if len(patterns) < 5:
                print(f"[!] Need more training data (found {len(patterns)}, minimum 5)")
                return False
            
            print(f"[*] Loaded {len(patterns)} patterns across {self.intent_count} intents")
            
            # 4. Split data (80% train, 20% test)
            try:
                # Stratified split - maintains class distribution
                X_train, X_test, y_train, y_test = train_test_split(
                    patterns, 
                    labels, 
                    test_size=0.2, 
                    random_state=42,
                    stratify=labels
                )
            except ValueError as e:
                # Fallback if stratification fails (some classes have < 2 samples)
                print("[!] Stratified split failed (likely classes with <2 samples). Falling back to random split.")
                X_train, X_test, y_train, y_test = train_test_split(
                    patterns, 
                    labels, 
                    test_size=0.2, 
                    random_state=42
                )
            
            # 5. Vectorize text
            self._init_vectorizer()  # Reset vectorizer
            X_train_vec = self.vectorizer.fit_transform(X_train)
            X_test_vec = self.vectorizer.transform(X_test)
            
            # 6. Train classifier
            # alpha=0.1 provides better smoothing for smaller datasets
            self.model = MultinomialNB(alpha=0.1)
            self.model.fit(X_train_vec, y_train)
            
            # 7. Calculate accuracy metrics
            self.train_accuracy = self.model.score(X_train_vec, y_train)
            self.test_accuracy = self.model.score(X_test_vec, y_test)
            self.training_samples = len(X_train)
            self.testing_samples = len(X_test)
            self.model_trained = True
            
            print(f"[*] Strict Split Stats - Train: {self.train_accuracy:.2%}, Test: {self.test_accuracy:.2%}")
            print(f"[+] Model trained on {self.training_samples} samples. {self.testing_samples} samples held for testing.")
            
            # 8. Save model
            self.save_model()
            
            return True
            
        except Exception as e:
            print(f"[!] Error training model: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def predict(self, text):
        """
        Predict intent for given text.
        
        Returns:
            tuple: (predicted_intent, confidence_score)
        """
        if not self.model_trained or self.model is None:
            return None, 0.0
        
        try:
            # Preprocess input
            processed_text = self.preprocessor.preprocess(text)
            
            # Vectorize
            text_vec = self.vectorizer.transform([processed_text])
            
            # Check if input has any matching features
            # If vector is all zeros, input doesn't match any learned vocabulary
            if text_vec.nnz == 0:
                print(f"[DEBUG] Input '{text}' has no matching features in vocabulary.")
                return None, 0.0
            
            # Get probability distribution over all classes
            probabilities = self.model.predict_proba(text_vec)[0]
            
            # Get highest probability and corresponding class
            max_prob = np.max(probabilities)
            pred_class_idx = np.argmax(probabilities)
            pred_class = self.model.classes_[pred_class_idx]
            
            return pred_class, max_prob
            
        except Exception as e:
            print(f"[DEBUG] Prediction error: {e}")
            return None, 0.0
    
    def get_response(self, text, return_confidence=False):
        """
        Get response for user query.
        
        Args:
            text: User's input text
            return_confidence: If True, return (response, intent, confidence)
            
        Returns:
            If return_confidence=False: response string or None
            If return_confidence=True: (response, intent, confidence) tuple
        """
        # Get prediction
        intent, confidence = self.predict(text)
        
        if return_confidence:
            response = None
            if intent and intent in self.responses and self.responses[intent]:
                response = random.choice(self.responses[intent])
            return response, intent, confidence
        
        # Check confidence threshold
        if intent and confidence >= self.CONFIDENCE_THRESHOLD and intent in self.responses:
            if self.responses[intent]:
                return random.choice(self.responses[intent])
        
        return None
    
    def get_model_info(self):
        """Get model statistics for admin dashboard"""
        return {
            'trained': self.model_trained,
            'train_accuracy': self.train_accuracy,
            'test_accuracy': self.test_accuracy,
            'intent_count': self.intent_count,
            'training_samples': self.training_samples,
            'testing_samples': self.testing_samples,
            'confidence_threshold': self.CONFIDENCE_THRESHOLD,
            'vectorizer_type': 'char_ngram' if self.USE_CHAR_NGRAMS else 'word_ngram'
        }
    
    def save_model(self):
        """Save trained model to disk"""
        model_dir = Path(__file__).parent.parent.parent / 'data' / 'ml_models'
        model_dir.mkdir(parents=True, exist_ok=True)
        
        # Save model components
        with open(model_dir / 'model.pkl', 'wb') as f:
            pickle.dump(self.model, f)
        
        with open(model_dir / 'vectorizer.pkl', 'wb') as f:
            pickle.dump(self.vectorizer, f)
        
        with open(model_dir / 'responses.pkl', 'wb') as f:
            pickle.dump(self.responses, f)
        
        # Save training statistics
        stats = {
            'train_accuracy': self.train_accuracy,
            'test_accuracy': self.test_accuracy,
            'training_samples': self.training_samples,
            'testing_samples': self.testing_samples,
            'intent_count': self.intent_count,
            'model_trained': self.model_trained,
            'saved_at': datetime.utcnow().isoformat()
        }
        
        with open(model_dir / 'stats.pkl', 'wb') as f:
            pickle.dump(stats, f)
        
        print(f"[+] Model saved to {model_dir}")
    
    def load_model(self):
        """Load trained model from disk"""
        model_dir = Path(__file__).parent.parent.parent / 'data' / 'ml_models'
        
        try:
            with open(model_dir / 'model.pkl', 'rb') as f:
                self.model = pickle.load(f)
            
            with open(model_dir / 'vectorizer.pkl', 'rb') as f:
                self.vectorizer = pickle.load(f)
            
            with open(model_dir / 'responses.pkl', 'rb') as f:
                self.responses = pickle.load(f)
            
            # Load statistics
            with open(model_dir / 'stats.pkl', 'rb') as f:
                stats = pickle.load(f)
                self.train_accuracy = stats.get('train_accuracy', 0)
                self.test_accuracy = stats.get('test_accuracy', 0)
                self.training_samples = stats.get('training_samples', 0)
                self.testing_samples = stats.get('testing_samples', 0)
                self.intent_count = stats.get('intent_count', len(self.responses))
                self.model_trained = stats.get('model_trained', False)
            
            print("[+] Model loaded successfully")
            return True
            
        except Exception as e:
            print(f"[!] No saved model found: {e}")
            return False
    
    def create_dataset_from_knowledge(self, knowledge_items):
        """
        Create ML dataset from existing knowledge base items.
        
        Args:
            knowledge_items: List of KnowledgeBase objects with keyword, response, variations
        """
        try:
            intents = []
            
            # Convert knowledge base items to intents
            for kb in knowledge_items:
                patterns = [kb.keyword]
                
                # Add variations if available
                if hasattr(kb, 'variations') and kb.variations:
                    patterns.extend([v.variation for v in kb.variations])
                
                intent = {
                    "tag": kb.keyword.replace(' ', '_').lower(),
                    "patterns": patterns,
                    "responses": [kb.response]
                }
                intents.append(intent)
            
            # Add common intents
            common_intents = [
                {
                    "tag": "greeting",
                    "patterns": ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"],
                    "responses": ["Hello! How can I help you today?", "Hi there! What can I do for you?"]
                },
                {
                    "tag": "farewell",
                    "patterns": ["bye", "goodbye", "see you", "take care", "see you later"],
                    "responses": ["Goodbye! Have a great day!", "See you later! Take care!"]
                },
                {
                    "tag": "thanks",
                    "patterns": ["thank you", "thanks", "thank you very much", "appreciate it"],
                    "responses": ["You're welcome!", "Glad I could help!", "Happy to assist!"]
                },
                {
                    "tag": "help",
                    "patterns": ["help", "what can you do", "how can you help", "assist me"],
                    "responses": ["I can help with exam dates, courses, departments, admissions, tuition, registration, and more!"]
                }
            ]
            
            # Combine all intents
            all_intents = common_intents + intents
            
            # Save dataset
            data_path = Path(__file__).parent.parent.parent / 'data' / 'ml_intents.json'
            dataset = {
                "intents": all_intents,
                "metadata": {
                    "created": datetime.utcnow().isoformat(),
                    "total_intents": len(all_intents),
                    "total_patterns": sum(len(intent['patterns']) for intent in all_intents)
                }
            }
            
            data_path.parent.mkdir(parents=True, exist_ok=True)
            with open(data_path, 'w', encoding='utf-8') as f:
                json.dump(dataset, f, indent=2, ensure_ascii=False)
            
            print(f"[+] Created ML dataset with {len(all_intents)} intents")
            return True
            
        except Exception as e:
            print(f"[!] Error creating dataset: {e}")
            return False


# Quick test
if __name__ == "__main__":
    print("=" * 50)
    print("ML Query Understanding - Test")
    print("=" * 50)
    
    bot = SimpleMLChatbot()
    
    # Try to load existing model
    if not bot.load_model():
        print("\n[*] Training new model...")
        bot.train_model()
    
    # Test queries
    test_queries = [
        "hello",
        "when are exams",
        "midterm schedule",
        "what is CS101",
        "random gibberish xyz",
        "tution fees",  # typo
        "exm dates",    # typo
    ]
    
    print("\n" + "=" * 50)
    print("Testing Queries:")
    print("=" * 50)
    
    for query in test_queries:
        response, intent, confidence = bot.get_response(query, return_confidence=True)
        status = "✅" if confidence >= 0.50 else "❌"
        print(f"\n{status} Query: '{query}'")
        print(f"   Intent: {intent} | Confidence: {confidence:.2%}")
        if response:
            print(f"   Response: {response[:80]}...")