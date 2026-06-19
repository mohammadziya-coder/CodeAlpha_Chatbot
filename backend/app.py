import datetime
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS
from bson import ObjectId

from config import Config
from db import (
    get_intents_collection,
    get_chat_logs_collection,
    get_sessions_collection,
    get_db,
    close_db
)
from nlp_engine import get_bot_response, train_model, load_saved_model

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

# Enable CORS for all routes (necessary for React app integration)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Load model weights on startup
with app.app_context():
    load_saved_model(Config.MODEL_PATH)

# Helper to serialize MongoDB ObjectIds to string
def serialize_doc(doc):
    if doc is None:
        return None
    doc["_id"] = str(doc["_id"])
    return doc

# ==========================================
# Chat Interface Endpoint
# ==========================================
@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_message = data.get("message", "").strip()
    session_id = data.get("session_id")
    
    if not user_message:
        return jsonify({"error": "Message is required."}), 400
        
    # Generate unique session if none exists
    if not session_id:
        session_id = str(uuid.uuid4())
        
    # Retrieve active session context
    sessions_col = get_sessions_collection()
    session_doc = sessions_col.find_one({"session_id": session_id})
    
    current_context = ""
    if session_doc:
        current_context = session_doc.get("context", "")
    else:
        # Create initial session state
        sessions_col.insert_one({
            "session_id": session_id,
            "context": "",
            "created_at": datetime.datetime.utcnow(),
            "updated_at": datetime.datetime.utcnow()
        })
        
    # Query chatbot engine
    bot_reply, matched_tag, confidence, updated_context = get_bot_response(
        user_message,
        session_context=current_context,
        model_save_path=Config.MODEL_PATH
    )
    
    # Update context in database
    sessions_col.update_one(
        {"session_id": session_id},
        {
            "$set": {
                "context": updated_context,
                "updated_at": datetime.datetime.utcnow()
            }
        }
    )
    
    # Log interaction
    logs_col = get_chat_logs_collection()
    logs_col.insert_one({
        "session_id": session_id,
        "user_message": user_message,
        "bot_response": bot_reply,
        "matched_tag": matched_tag,
        "confidence": confidence,
        "context_state": current_context,
        "timestamp": datetime.datetime.utcnow()
    })
    
    return jsonify({
        "response": bot_reply,
        "session_id": session_id,
        "context": updated_context,
        "tag": matched_tag,
        "confidence": confidence
    })


# ==========================================
# Admin Panel: Intents CRUD
# ==========================================
@app.route("/api/admin/intents", methods=["GET"])
def get_intents():
    intents_col = get_intents_collection()
    intents = [serialize_doc(i) for i in intents_col.find({})]
    return jsonify(intents)

@app.route("/api/admin/intents", methods=["POST"])
def add_intent():
    data = request.get_json() or {}
    tag = data.get("tag", "").strip().lower()
    patterns = data.get("patterns", [])
    responses = data.get("responses", [])
    context_set = data.get("context_set", "").strip()
    context_filter = data.get("context_filter", "").strip()
    
    if not tag or not patterns or not responses:
        return jsonify({"error": "Tag, patterns, and responses are required fields."}), 400
        
    intents_col = get_intents_collection()
    
    # Verify duplicates
    if intents_col.find_one({"tag": tag}):
        return jsonify({"error": f"Intent tag '{tag}' already exists."}), 400
        
    new_intent = {
        "tag": tag,
        "patterns": [p.strip() for p in patterns if p.strip()],
        "responses": [r.strip() for r in responses if r.strip()],
        "context_set": context_set,
        "context_filter": context_filter
    }
    
    result = intents_col.insert_one(new_intent)
    new_intent["_id"] = str(result.inserted_id)
    return jsonify(new_intent), 201

@app.route("/api/admin/intents/<id>", methods=["PUT"])
def update_intent(id):
    data = request.get_json() or {}
    tag = data.get("tag", "").strip().lower()
    patterns = data.get("patterns", [])
    responses = data.get("responses", [])
    context_set = data.get("context_set", "").strip()
    context_filter = data.get("context_filter", "").strip()
    
    if not tag or not patterns or not responses:
        return jsonify({"error": "Tag, patterns, and responses are required."}), 400
        
    intents_col = get_intents_collection()
    
    # Check if tag exists on other document
    existing = intents_col.find_one({"tag": tag})
    if existing and str(existing["_id"]) != id:
        return jsonify({"error": f"Tag name '{tag}' already taken by another intent."}), 400
        
    updated = {
        "tag": tag,
        "patterns": [p.strip() for p in patterns if p.strip()],
        "responses": [r.strip() for r in responses if r.strip()],
        "context_set": context_set,
        "context_filter": context_filter
    }
    
    result = intents_col.update_one({"_id": ObjectId(id)}, {"$set": updated})
    if result.matched_count == 0:
        return jsonify({"error": "Intent not found."}), 404
        
    updated["_id"] = id
    return jsonify(updated)

@app.route("/api/admin/intents/<id>", methods=["DELETE"])
def delete_intent(id):
    intents_col = get_intents_collection()
    result = intents_col.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 0:
        return jsonify({"error": "Intent not found."}), 404
    return jsonify({"message": "Intent deleted successfully."})


# ==========================================
# Admin Panel: Retraining Trigger
# ==========================================
@app.route("/api/admin/train", methods=["POST"])
def train():
    try:
        train_model(Config.MODEL_PATH)
        return jsonify({"message": "Model retrained and loaded successfully!"})
    except Exception as e:
        return jsonify({"error": f"Training failed: {str(e)}"}), 500


# ==========================================
# Admin Panel: Logs Inspection
# ==========================================
@app.route("/api/admin/logs", methods=["GET"])
def get_logs():
    limit = int(request.args.get("limit", 100))
    logs_col = get_chat_logs_collection()
    logs = [serialize_doc(l) for l in logs_col.find({}).sort("timestamp", -1).limit(limit)]
    return jsonify(logs)


# ==========================================
# Admin Panel: Analytics
# ==========================================
@app.route("/api/admin/analytics", methods=["GET"])
def get_analytics():
    logs_col = get_chat_logs_collection()
    intents_col = get_intents_collection()
    
    total_messages = logs_col.count_documents({})
    
    # 1. Calculate average confidence
    pipeline_conf = [
        {"$group": {"_id": None, "avg_conf": {"$avg": "$confidence"}}}
    ]
    conf_res = list(logs_col.aggregate(pipeline_conf))
    avg_conf = conf_res[0]["avg_conf"] if conf_res else 0.0
    
    # 2. Tag Distribution (most matched intents)
    pipeline_tags = [
        {"$group": {"_id": "$matched_tag", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    tag_res = list(logs_col.aggregate(pipeline_tags))
    tag_distribution = {item["_id"]: item["count"] for item in tag_res}
    
    # 3. Fallback queries (questions chatbot failed to answer)
    fallback_queries = [
        serialize_doc(l) for l in logs_col.find(
            {"matched_tag": "fallback"},
            {"user_message": 1, "timestamp": 1}
        ).sort("timestamp", -1).limit(20)
    ]
    
    # 4. Message count per day (last 7 days)
    today = datetime.datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    seven_days_ago = today - datetime.timedelta(days=7)
    
    pipeline_daily = [
        {"$match": {"timestamp": {"$gte": seven_days_ago}}},
        {"$group": {
            "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}},
            "count": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}}
    ]
    daily_res = list(logs_col.aggregate(pipeline_daily))
    daily_volume = {item["_id"]: item["count"] for item in daily_res}
    
    # Fill in dates with zero messages to guarantee stable chart output
    for i in range(8):
        date_str = (today - datetime.timedelta(days=i)).strftime("%Y-%m-%d")
        if date_str not in daily_volume:
            daily_volume[date_str] = 0
            
    sorted_daily = sorted([{"date": k, "count": v} for k, v in daily_volume.items()], key=lambda x: x["date"])

    # 5. Core summary numbers
    num_intents = intents_col.count_documents({})
    
    return jsonify({
        "total_messages": total_messages,
        "avg_confidence": round(avg_conf, 2),
        "total_intents": num_intents,
        "tag_distribution": tag_distribution,
        "fallback_queries": fallback_queries,
        "daily_volume": sorted_daily
    })


if __name__ == "__main__":
    app.run(host=Config.HOST, port=Config.PORT, debug=False)
