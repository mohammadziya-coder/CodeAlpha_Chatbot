from db import get_intents_collection

initial_intents = [
    {
        "tag": "greeting",
        "patterns": [
            "hi",
            "hello",
            "hey",
            "is anyone there",
            "greetings",
            "good day",
            "howdy",
            "yo"
        ],
        "responses": [
            "Hello! How can I help you today?",
            "Hi there! What can I do for you?",
            "Greetings! How can I assist you?",
            "Hey! Great to see you. How can I help?"
        ],
        "context_set": "",
        "context_filter": ""
    },
    {
        "tag": "goodbye",
        "patterns": [
            "bye",
            "goodbye",
            "see you later",
            "i am leaving",
            "have a good day",
            "talk to you later",
            "exit"
        ],
        "responses": [
            "Goodbye! Have a wonderful day.",
            "Bye! Hope to assist you again soon.",
            "Farewell! Feel free to reach out if you have more questions.",
            "See you! Take care."
        ],
        "context_set": "",
        "context_filter": ""
    },
    {
        "tag": "thanks",
        "patterns": [
            "thanks",
            "thank you",
            "awesome",
            "that helps",
            "thank you very much",
            "great help",
            "perfect"
        ],
        "responses": [
            "You're very welcome! I'm here to help.",
            "Anytime! Let me know if there's anything else.",
            "Glad I could help! Have a great day.",
            "You are welcome! Happy to assist."
        ],
        "context_set": "",
        "context_filter": ""
    },
    {
        "tag": "about",
        "patterns": [
            "who are you",
            "what is this",
            "what can you do",
            "what are you",
            "explain your purpose"
        ],
        "responses": [
            "I am CodeAlpha's AI-Powered Retrieval Chatbot, built using Python Flask, NLTK, and React.",
            "I am a virtual assistant designed to answer your FAQs and help you navigate our services.",
            "I use Natural Language Processing to understand your questions and provide relevant answers instantly!"
        ],
        "context_set": "",
        "context_filter": ""
    },
    {
        "tag": "hours",
        "patterns": [
            "what are your hours",
            "when are you open",
            "opening hours",
            "working hours",
            "operating times"
        ],
        "responses": [
            "Our support hours are Monday through Friday, 9:00 AM to 5:00 PM EST.",
            "We are open for business from 9 AM to 5 PM EST, Monday to Friday. However, I am online 24/7!"
        ],
        "context_set": "",
        "context_filter": ""
    },
    {
        "tag": "contact",
        "patterns": [
            "how can I contact you",
            "support email",
            "customer support number",
            "phone number",
            "contact details",
            "speak to a human"
        ],
        "responses": [
            "You can email our support team at support@codealpha.com or call us at +1 (800) 555-0199.",
            "Our contact details are: Email: support@codealpha.com | Phone: +1 (800) 555-0199. Office hours: M-F 9AM-5PM EST."
        ],
        "context_set": "",
        "context_filter": ""
    },
    {
        "tag": "payments",
        "patterns": [
            "what payments do you accept",
            "credit cards",
            "paypal",
            "payment methods",
            "how do I pay",
            "do you accept apple pay"
        ],
        "responses": [
            "We accept major credit cards (Visa, MasterCard, Amex), PayPal, and Apple Pay.",
            "You can pay using credit/debit cards, PayPal, and Apple Pay. All transactions are securely processed."
        ],
        "context_set": "",
        "context_filter": ""
    },
    {
        "tag": "refunds",
        "patterns": [
            "refund policy",
            "can I get a refund",
            "how to return",
            "return items",
            "money back guarantee"
        ],
        "responses": [
            "We offer a 30-day money-back guarantee. If you're not satisfied, return the product within 30 days for a full refund.",
            "To initiate a return, please visit codealpha.com/returns or contact support@codealpha.com with your order number."
        ],
        "context_set": "",
        "context_filter": ""
    },
    {
        "tag": "password_reset",
        "patterns": [
            "forgot password",
            "reset password",
            "how to reset my password",
            "change password",
            "cannot login"
        ],
        "responses": [
            "To reset your password: Go to the Login page, click 'Forgot Password', enter your email, and follow the link sent to your inbox."
        ],
        "context_set": "",
        "context_filter": ""
    },
    # Contextual Flows: Order -> Select Product
    {
        "tag": "start_order",
        "patterns": [
            "i want to order",
            "place an order",
            "buy a product",
            "purchase items"
        ],
        "responses": [
            "Excellent! I can help you place an order. Would you like to check out our product catalog? (Please reply with 'yes' or 'show catalog')"
        ],
        "context_set": "order_flow",
        "context_filter": ""
    },
    {
        "tag": "catalog_yes",
        "patterns": [
            "yes",
            "yeah",
            "sure",
            "show catalog",
            "view catalog",
            "catalog please"
        ],
        "responses": [
            "Great! Our hot items are: 1. AI Starter Kit ($49) | 2. Cloud Developer Suite ($99) | 3. Enterprise Plan ($249). Which item number would you like to buy?"
        ],
        "context_set": "item_selection",
        "context_filter": "order_flow"
    },
    {
        "tag": "select_item",
        "patterns": [
            "1",
            "2",
            "3",
            "ai starter kit",
            "cloud developer suite",
            "enterprise plan",
            "first one",
            "second one",
            "third one"
        ],
        "responses": [
            "Excellent choice! I have added that item to your cart. You can complete the checkout on our payments page. Can I help you with anything else?"
        ],
        "context_set": "",
        "context_filter": "item_selection"
    }
]

def seed_db():
    print("Connecting to intents database...")
    collection = get_intents_collection()
    
    # Check count to prevent duplicating on every launch unless empty
    count = collection.count_documents({})
    if count > 0:
        print(f"Intents collection already contains {count} records. Skipping seeding to prevent overwrite.")
        return
        
    print(f"Seeding {len(initial_intents)} default intents...")
    collection.insert_many(initial_intents)
    print("Database seeding completed successfully.")

if __name__ == "__main__":
    seed_db()
