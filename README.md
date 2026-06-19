# AlphaCore AI: Cloud-Hosted AI Chatbot System

An enterprise-ready, cloud-hosted, retrieval-based chatbot system built for high performance and modular integration. It features a modern React.js frontend wrapper, a Python Flask API microservice, a custom NumPy feedforward neural network classifier (leveraging NLTK for text preprocessing), and a MongoDB Atlas storage backend.

## Project Features

- **Conversational Interface**: Chat UI with speech indicators, auto-scrolling bubble frames, and quick reply chips.
- **Deep Space Theme**: Custom glassmorphism variables, dark mode styling, and dynamic CSS transition animations.
- **Context-Aware Interactions**: Support for nested question trees (e.g., ordering flow inputs matching target filters).
- **Control Panel**: Administrative panel displaying live session counts, accuracy graphs, and message volume over time.
- **Intent Seeding & Management**: Full CRUD interface for adding, editing, and deleting FAQs and patterns.
- **Actionable Analytics**: View unresolved "fallback" queries that the chatbot did not understand and create standard intents directly from them.
- **Direct Model Retraining**: Trigger neural network classification retraining dynamically from the GUI.

---

## Technical Architecture

```
                                  +------------------------------------+
                                  |            React Client            |
                                  |    (Chat Interface & Admin Panel)  |
                                  +-----------------+------------+-----+
                                                    |            ^
                                       /api/chat    |            |   JSON Payload
                                   Intent CRUD API  |            |   Performance Metrics
                                                    v            |
                                  +------------------------------+-----+
                                  |         Flask Backend              |
                                  |   (REST Endpoint Controllers)      |
                                  +--------+------------------+--------+
                                           |                  |
                       Inference / Train   |                  |  Read / Write Logs
                                           v                  v
                   +-----------------------+-----+   +--------+-----------+
                   |          NLP Engine         |   |   MongoDB Atlas    |
                   |   (NLTK Stemming & NumPy    |   |   (Logs, Intents,  |
                   |    Feedforward Classifier)  |   |    Sessions Collections)
                   +-----------------------------+   +--------------------+
```

---

## Repository Structure

```
CodeAlpha_Chatbot/
├── backend/
│   ├── app.py                  # Flask entrypoint serving API routes
│   ├── config.py               # Environments variable loader
│   ├── db.py                   # MongoDB Atlas client connections
│   ├── nlp_engine.py           # NLP stemming, custom MLP training & Cosine Fallback
│   ├── seed.py                 # Initial FAQ data seeder script
│   └── requirements.txt        # Python library dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatWindow.jsx  # Customer floating Chatbot bubble
│   │   │   ├── AdminDashboard.jsx # KPI statistics and SVG message charts
│   │   │   ├── IntentManager.jsx  # Intent patterns CRUD manager
│   │   │   └── LogViewer.jsx      # Conversation interaction ledger
│   │   ├── App.jsx             # Shell router (Demo vs Admin layout)
│   │   ├── index.css           # Glassmorphism aesthetics & design tokens
│   │   └── main.jsx
│   ├── index.html              # Core HTML structure & SEO optimization
│   ├── package.json
│   └── vite.config.js
└── documentation/
    ├── DEPLOYMENT.md           # Cloud setup instructions (Render & AWS EC2)
    ├── VIDEO_SCRIPT.md         # Voice script for project presentation
    └── INTERNSHIP_REPORT.md    # CodeAlpha Internship report artifact
```

---

## Local Installation & Setup

### Prerequisites
- Node.js (v18+)
- Python (v3.9+)
- MongoDB (Local instance running, or MongoDB Atlas connection string)

### 1. Backend Configuration
Navigate to the backend folder and set up a virtual environment:
```bash
cd backend
python -m venv venv

# Activate on Windows:
venv\Scripts\activate

# Install requirements:
pip install -r requirements.txt
```

Create a `.env` file in the `backend` folder:
```env
PORT=5000
HOST=0.0.0.0
MONGO_URI=mongodb+srv://<username>:<password>@cluster0.mongodb.net/chatbot_db
SECRET_KEY=custom-super-secret-key
MODEL_PATH=model_data.json
```

Seed the default database data and start the server:
```bash
python seed.py
python app.py
```

### 2. Frontend Configuration
Open a separate terminal shell, navigate to the frontend folder, and install node packages:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` to interact with the application.

---

## API Specifications

### 1. Conversational Engine
- **Endpoint**: `/api/chat`
- **Method**: `POST`
- **Payload**:
  ```json
  {
    "message": "Hello!",
    "session_id": "uuid-v4-string"
  }
  ```
- **Response**:
  ```json
  {
    "response": "Hello! How can I help you today?",
    "session_id": "uuid-v4-string",
    "context": "",
    "tag": "greeting",
    "confidence": 0.99
  }
  ```

### 2. Retrieve FAQ Database
- **Endpoint**: `/api/admin/intents`
- **Method**: `GET`
- **Response**: `Array` of intent objects containing patterns and responses.

### 3. Model Training Trigger
- **Endpoint**: `/api/admin/train`
- **Method**: `POST`
- **Response**:
  ```json
  {
    "message": "Model retrained and loaded successfully!"
  }
  ```
