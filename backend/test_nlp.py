import os
import json
import numpy as np
import unittest
from unittest.mock import patch, MagicMock

import nlp_engine

class TestNLPAndClassifier(unittest.TestCase):
    
    def test_text_normalization(self):
        """
        Tests clean_up_sentence correctly stems and tokenizes inputs.
        """
        sentence = "Are you checking the status of my orders?"
        tokens = nlp_engine.clean_up_sentence(sentence)
        
        # Stems: checking -> check, status -> statu, orders -> order
        expected = ["are", "you", "check", "the", "statu", "of", "my", "order"]
        self.assertEqual(tokens, expected)

    def test_bag_of_words(self):
        """
        Tests bag_of_words correctly transforms tokenized lists into binary arrays.
        """
        vocab = ["hello", "bye", "order", "help", "payment"]
        query = ["hello", "order", "thanks"]
        bow_vector = nlp_engine.bag_of_words(query, vocab)
        
        # Match array shape and value mapping (1 for matches, 0 for missing)
        self.assertEqual(len(bow_vector), len(vocab))
        np.testing.assert_array_equal(bow_vector, np.array([1.0, 0.0, 1.0, 0.0, 0.0], dtype=np.float32))

    def test_neural_network_dimensions(self):
        """
        Tests neural network dimensions and forward-propagation math.
        """
        input_sz = 10
        hidden_sz = 8
        classes_sz = 3
        
        nn = nlp_engine.NeuralNetwork(input_sz, hidden_sz, classes_sz)
        
        # Check matrix shapes
        self.assertEqual(nn.W1.shape, (input_sz, hidden_sz))
        self.assertEqual(nn.b1.shape, (1, hidden_sz))
        self.assertEqual(nn.W2.shape, (hidden_sz, hidden_sz))
        self.assertEqual(nn.b2.shape, (1, hidden_sz))
        self.assertEqual(nn.W3.shape, (hidden_sz, classes_sz))
        self.assertEqual(nn.b3.shape, (1, classes_sz))
        
        # Test forward pass with synthetic batch of size 2
        X = np.random.randn(2, input_sz)
        probs = nn.forward(X)
        self.assertEqual(probs.shape, (2, classes_sz))
        
        # Check Softmax outputs sum to 1.0 per row
        for row in probs:
            self.assertAlmostEqual(np.sum(row), 1.0, places=5)

    @patch('nlp_engine.get_intents_collection')
    def test_model_training_and_serialization(self, mock_get_collection):
        """
        Mocks the database intents collection, trains the network, serializes,
        and reloading it to ensure complete state conservation.
        """
        # Mock dataset
        dummy_intents = [
            {
                "tag": "greet",
                "patterns": ["hi", "hello"],
                "responses": ["Hi there!"],
                "context_set": "",
                "context_filter": ""
            },
            {
                "tag": "exit",
                "patterns": ["bye", "goodbye"],
                "responses": ["Bye!"],
                "context_set": "",
                "context_filter": ""
            }
        ]
        
        mock_col = MagicMock()
        mock_col.find.return_return = dummy_intents
        mock_col.find.return_value = dummy_intents
        mock_get_collection.return_value = mock_col
        
        test_model_file = "test_model_data.json"
        
        try:
            # 1. Train model on dummy dataset
            success = nlp_engine.train_model(test_model_file)
            self.assertTrue(success)
            self.assertTrue(os.path.exists(test_model_file))
            
            # 2. Check metadata keys inside serialized file
            with open(test_model_file, "r") as f:
                data = json.load(f)
            self.assertIn("words", data)
            self.assertIn("classes", data)
            self.assertIn("weights", data)
            self.assertEqual(data["classes"], ["exit", "greet"])
            
            # 3. Load model weights
            nlp_engine.load_saved_model(test_model_file)
            self.assertEqual(nlp_engine._classes, ["exit", "greet"])
            
            # 4. Predict
            resp, tag, score, ctx = nlp_engine.get_bot_response("hello", model_save_path=test_model_file)
            self.assertEqual(tag, "greet")
            self.assertEqual(resp, "Hi there!")
            self.assertGreaterEqual(score, 0.4)
            
        finally:
            # Clean up test output file
            if os.path.exists(test_model_file):
                os.remove(test_model_file)

if __name__ == "__main__":
    unittest.main()
