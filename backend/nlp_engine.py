import json
import os
import math
import numpy as np
import nltk
from nltk.stem.porter import PorterStemmer
from db import get_intents_collection

# Ensure necessary NLTK packages are downloaded
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

stemmer = PorterStemmer()

def clean_up_sentence(sentence):
    """
    Tokenizes and stems each word in the sentence.
    """
    sentence_words = nltk.word_tokenize(sentence.lower())
    # Stem each word, ignoring standard punctuation
    ignore_words = ['?', '!', '.', ',', ';', ':', '-', '_']
    stemmed_words = [stemmer.stem(w) for w in sentence_words if w not in ignore_words]
    return stemmed_words

def bag_of_words(tokenized_sentence, all_words):
    """
    Returns a bag of words array:
    1 for each word in the all_words vocabulary that exists in the tokenized sentence, 0 otherwise.
    """
    bag = np.zeros(len(all_words), dtype=np.float32)
    for w in tokenized_sentence:
        for i, word in enumerate(all_words):
            if word == w:
                bag[i] = 1.0
    return bag

# ==========================================
# Pure NumPy Multi-layer Perceptron (MLP)
# ==========================================
class NeuralNetwork:
    def __init__(self, input_size, hidden_size, num_classes):
        """
        Initializes a 3-layer neural network (Input -> Hidden 1 -> Hidden 2 -> Output)
        """
        # Xavier/Glorot initialization for weights
        self.W1 = np.random.randn(input_size, hidden_size) / math.sqrt(input_size)
        self.b1 = np.zeros((1, hidden_size))
        
        self.W2 = np.random.randn(hidden_size, hidden_size) / math.sqrt(hidden_size)
        self.b2 = np.zeros((1, hidden_size))
        
        self.W3 = np.random.randn(hidden_size, num_classes) / math.sqrt(hidden_size)
        self.b3 = np.zeros((1, num_classes))

    def relu(self, x):
        return np.maximum(0, x)

    def softmax(self, x):
        # Shift input for numerical stability
        exp_x = np.exp(x - np.max(x, axis=1, keepdims=True))
        return exp_x / np.sum(exp_x, axis=1, keepdims=True)

    def forward(self, X):
        self.z1 = np.dot(X, self.W1) + self.b1
        self.a1 = self.relu(self.z1)
        
        self.z2 = np.dot(self.a1, self.W2) + self.b2
        self.a2 = self.relu(self.z2)
        
        self.z3 = np.dot(self.a2, self.W3) + self.b3
        self.probs = self.softmax(self.z3)
        return self.probs

    def train(self, X, y, epochs=1000, lr=0.01):
        """
        Trains the network using basic backpropagation with SGD/Mini-batch.
        """
        num_samples = X.shape[0]
        for epoch in range(epochs):
            # Forward pass
            probs = self.forward(X)
            
            # Loss: Categorical Cross-Entropy
            # Avoid divide-by-zero with small epsilon
            loss = -np.sum(y * np.log(probs + 1e-15)) / num_samples
            
            # Backpropagation
            # Gradient at output layer z3
            dz3 = (probs - y) / num_samples
            dW3 = np.dot(self.a2.T, dz3)
            db3 = np.sum(dz3, axis=0, keepdims=True)
            
            # Gradient at hidden layer 2
            da2 = np.dot(dz3, self.W3.T)
            dz2 = da2 * (self.z2 > 0) # ReLU derivative
            dW2 = np.dot(self.a1.T, dz2)
            db2 = np.sum(dz2, axis=0, keepdims=True)
            
            # Gradient at hidden layer 1
            da1 = np.dot(dz2, self.W2.T)
            dz1 = da1 * (self.z1 > 0) # ReLU derivative
            dW1 = np.dot(X.T, dz1)
            db1 = np.sum(dz1, axis=0, keepdims=True)
            
            # Parameter updates
            self.W3 -= lr * dW3
            self.b3 -= lr * db3
            self.W2 -= lr * dW2
            self.b2 -= lr * db2
            self.W1 -= lr * dW1
            self.b1 -= lr * db1
            
            if (epoch + 1) % 100 == 0:
                print(f"Epoch [{epoch+1}/{epochs}], Loss: {loss:.4f}")

    def serialize(self):
        """
        Exports the weight matrices to list formats for JSON serialization.
        """
        return {
            "W1": self.W1.tolist(), "b1": self.b1.tolist(),
            "W2": self.W2.tolist(), "b2": self.b2.tolist(),
            "W3": self.W3.tolist(), "b3": self.b3.tolist()
        }

    def load_weights(self, weights_dict):
        """
        Loads weight matrices from serialized lists.
        """
        self.W1 = np.array(weights_dict["W1"])
        self.b1 = np.array(weights_dict["b1"])
        self.W2 = np.array(weights_dict["W2"])
        self.b2 = np.array(weights_dict["b2"])
        self.W3 = np.array(weights_dict["W3"])
        self.b3 = np.array(weights_dict["b3"])

# Global state for loaded model configuration
_loaded_model = None
_all_words = []
_classes = []

def train_model(model_save_path="model_data.json"):
    """
    Fetches intents from MongoDB, trains the NeuralNetwork, and saves it to a file.
    """
    global _loaded_model, _all_words, _classes
    
    collection = get_intents_collection()
    intents = list(collection.find({}))
    
    if not intents:
        print("No intents found in DB to train on. Seeding database first...")
        from seed import seed_db
        seed_db()
        intents = list(collection.find({}))
        if not intents:
            raise ValueError("Failed to retrieve training data from DB.")

    all_words = []
    classes = []
    xy = []
    
    for intent in intents:
        tag = intent["tag"]
        if tag not in classes:
            classes.append(tag)
        for pattern in intent["patterns"]:
            w = clean_up_sentence(pattern)
            all_words.extend(w)
            xy.append((w, tag))
            
    # Stem and unique the words, then sort
    all_words = sorted(list(set(all_words)))
    classes = sorted(list(set(classes)))
    
    X_train = []
    y_train = []
    
    for (pattern_sentence, tag) in xy:
        bag = bag_of_words(pattern_sentence, all_words)
        X_train.append(bag)
        
        # One-hot encoding
        label = classes.index(tag)
        one_hot = np.zeros(len(classes))
        one_hot[label] = 1.0
        y_train.append(one_hot)
        
    X_train = np.array(X_train, dtype=np.float32)
    y_train = np.array(y_train, dtype=np.float32)
    
    # Define Network architecture
    input_size = len(all_words)
    hidden_size = 16
    num_classes = len(classes)
    
    print(f"Training parameters: Vocabulary size = {input_size}, Unique Classes = {num_classes}")
    nn = NeuralNetwork(input_size, hidden_size, num_classes)
    nn.train(X_train, y_train, epochs=800, lr=0.1)
    
    # Save parameters
    model_data = {
        "words": all_words,
        "classes": classes,
        "weights": nn.serialize(),
        "input_size": input_size,
        "hidden_size": hidden_size,
        "num_classes": num_classes
    }
    
    with open(model_save_path, "w") as f:
        json.dump(model_data, f)
        
    print(f"Model successfully saved to {model_save_path}")
    
    # Update loaded globals
    _loaded_model = nn
    _all_words = all_words
    _classes = classes
    
    return True

def load_saved_model(model_save_path="model_data.json"):
    """
    Loads model parameters and weights from file. Trains a new model if file not found.
    """
    global _loaded_model, _all_words, _classes
    
    if not os.path.exists(model_save_path):
        print(f"Model file {model_save_path} not found. Starting automatic training...")
        train_model(model_save_path)
        return
        
    try:
        with open(model_save_path, "r") as f:
            model_data = json.load(f)
            
        _all_words = model_data["words"]
        _classes = model_data["classes"]
        
        input_size = model_data["input_size"]
        hidden_size = model_data["hidden_size"]
        num_classes = model_data["num_classes"]
        
        nn = NeuralNetwork(input_size, hidden_size, num_classes)
        nn.load_weights(model_data["weights"])
        _loaded_model = nn
        print(f"Model weights loaded successfully from {model_save_path}")
    except Exception as e:
        print(f"Failed to load saved model: {e}. Retraining...")
        train_model(model_save_path)


# ==========================================
# Cosine Similarity Fallback Engine
# ==========================================
def calculate_tf_idf_similarity(query, documents):
    """
    A lightweight, pure-Python retrieval engine using Bag-of-Words Cosine Similarity.
    Matches the query against all patterns in documents to return the best matching document.
    """
    query_tokens = clean_up_sentence(query)
    if not query_tokens:
        return None, 0.0
        
    best_match = None
    best_score = 0.0
    
    # Simple Term-Frequency cosine similarity
    for doc in documents:
        for pattern in doc.get("patterns", []):
            pattern_tokens = clean_up_sentence(pattern)
            if not pattern_tokens:
                continue
            
            # Vocab of the pair
            vocab = set(query_tokens + pattern_tokens)
            
            # Vectors
            v_q = np.array([query_tokens.count(w) for w in vocab])
            v_p = np.array([pattern_tokens.count(w) for w in vocab])
            
            dot_product = np.dot(v_q, v_p)
            norm_q = np.linalg.norm(v_q)
            norm_p = np.linalg.norm(v_p)
            
            if norm_q > 0 and norm_p > 0:
                similarity = dot_product / (norm_q * norm_p)
                if similarity > best_score:
                    best_score = similarity
                    best_match = doc
                    
    return best_match, float(best_score)


# ==========================================
# Response Resolution & Session Context
# ==========================================
def get_bot_response(user_message, session_context=None, model_save_path="model_data.json"):
    """
    Main entrypoint: Classifies input sentence, handles session context, and retrieves response.
    Returns: (response_text, matched_tag, confidence_score, updated_context)
    """
    global _loaded_model, _all_words, _classes
    
    if _loaded_model is None:
        load_saved_model(model_save_path)
        
    cleaned_input = clean_up_sentence(user_message)
    
    # 1. Fallback if input is empty
    if len(cleaned_input) == 0:
        return ("I didn't catch that. Could you please say something?", "fallback", 0.0, session_context)
        
    # 2. Vectorize input & predict
    X = bag_of_words(cleaned_input, _all_words)
    # Reshape for single sample prediction: [1, input_size]
    X = X.reshape(1, -1)
    
    probs = _loaded_model.forward(X)[0]
    
    # 3. Retrieve eligible intents from Database to cross-reference constraints
    collection = get_intents_collection()
    intents = list(collection.find({}))
    
    # Store candidates sorted by prediction probability
    sorted_indices = np.argsort(probs)[::-1]
    
    matched_tag = None
    confidence = 0.0
    matched_intent = None
    
    # Loop over predictions to find the first candidate that meets context conditions
    for idx in sorted_indices:
        tag = _classes[idx]
        score = probs[idx]
        
        # Find DB record
        intent_record = next((i for i in intents if i["tag"] == tag), None)
        if not intent_record:
            continue
            
        context_filter = intent_record.get("context_filter", "")
        
        # 1. Strict contextual match (if session context matches intent filter)
        if context_filter and session_context == context_filter:
            matched_tag = tag
            confidence = score
            matched_intent = intent_record
            break
            
        # 2. General intent match with high confidence (overrides active context flows for exit/help/greetings)
        if not context_filter and score > 0.65:
            matched_tag = tag
            confidence = score
            matched_intent = intent_record
            break
            
        # 3. General intent match and we are NOT currently in a contextual flow
        if not context_filter and not session_context:
            matched_tag = tag
            confidence = score
            matched_intent = intent_record
            break
                
    # Confidence threshold check (e.g. 0.5)
    # If confidence is low, trigger the TF-IDF / Cosine Similarity retrieval fallback.
    if confidence < 0.5:
        print(f"Low prediction confidence ({confidence:.2f}). Triggering Cosine Similarity retrieval...")
        retrieved_intent, retrieval_score = calculate_tf_idf_similarity(user_message, intents)
        
        # If retrieval is confident enough (e.g. > 0.35 similarity), use it!
        if retrieved_intent and retrieval_score > 0.35:
            # Verify context constraints for retrieved intent
            ret_filter = retrieved_intent.get("context_filter", "")
            if not ret_filter or session_context == ret_filter:
                matched_tag = retrieved_intent["tag"]
                confidence = retrieval_score
                matched_intent = retrieved_intent
                print(f"Retrieval matched tag: {matched_tag} with score {retrieval_score:.2f}")

    # 4. Resolve response selection & context modification
    if matched_intent and confidence >= 0.4:
        import random
        response = random.choice(matched_intent["responses"])
        
        # Update context based on intent rules
        next_context = matched_intent.get("context_set", "")
        # If context_set is empty, we don't automatically overwrite context unless the intent has no filter.
        # But for general intent success, if they say goodbye or thanks, clear the context
        if matched_tag in ["goodbye", "thanks"]:
            next_context = ""
        elif not next_context:
            # Maintain existing context if the matched intent doesn't set a new one
            next_context = session_context
            
        return (response, matched_tag, float(confidence), next_context)
    else:
        # Final Fallback Response if both neural net and retrieval score are below limit
        fallback_msg = "I'm sorry, I couldn't find a matching answer for that in my system. Could you try rephrasing your question or checking our Admin panel?"
        return (fallback_msg, "fallback", 0.0, session_context)
