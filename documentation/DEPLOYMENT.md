# Cloud Deployment Guide

This document describes how to deploy the AI-Powered Chatbot system to production environments using **Render** or **AWS EC2**.

---

## Option 1: Deployment on Render (Easiest)

Render is a cloud platform that supports automatic git deployments for Python backends and static frontends.

### 1. Deploy MongoDB Atlas (Database)
1. Sign up for a free account at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas).
2. Create a free shared cluster (M0 Sandbox).
3. Under **Network Access**, allow access from anywhere (`0.0.0.0/0`) so Render services can connect.
4. Under **Database Access**, create a user and password.
5. Copy the connection string: `mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/chatbot_db?retryWrites=true&w=majority`.

### 2. Deploy Python Flask Backend
1. Sign up at [Render](https://render.com).
2. Click **New +** > **Web Service**.
3. Connect your GitHub repository containing the chatbot code.
4. Set the following parameters:
   - **Root Directory**: `backend`
   - **Runtime**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app` (You must add `gunicorn` to your requirements.txt or run `python app.py`)
5. Under **Environment Variables**, add:
   - `MONGO_URI`: (Your MongoDB Atlas connection URI copied in Step 1)
   - `PORT`: `5000`
   - `SECRET_KEY`: (Any random string)
   - `MODEL_PATH`: `model_data.json`
6. Click **Deploy Web Service**. Render will provision the container and start the Flask API. Note down the backend URL (e.g., `https://chatbot-backend.onrender.com`).

### 3. Deploy React Frontend
1. In the React code, update the `API_BASE` variable inside `ChatWindow.jsx`, `IntentManager.jsx`, `LogViewer.jsx`, and `App.jsx` to point to your Render backend URL (e.g., `https://chatbot-backend.onrender.com`). Or configure it to automatically check window environments.
2. In the Render Dashboard, click **New +** > **Static Site**.
3. Connect your GitHub repository.
4. Set the following parameters:
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Publish Directory**: `dist`
5. Under **Redirects/Rewrites**, add a rewrite rule to handle single-page routing:
   - **Source**: `/*`
   - **Destination**: `/index.html`
   - **Action**: `Rewrite`
6. Click **Deploy Static Site**.

---

## Option 2: Deployment on AWS EC2 (Dockerized)

This setup uses Docker and Docker Compose to launch the React frontend, Flask backend, and a local MongoDB instance (if Atlas isn't used) behind an Nginx reverse proxy on a single AWS EC2 instance.

### 1. Docker Files Setup
Create these container manifests inside the project directory:

#### Backend Dockerfile (`backend/Dockerfile`):
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

#### Frontend Dockerfile (`frontend/Dockerfile`):
```dockerfile
# Build phase
FROM node:18-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# Nginx production phase
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### Frontend Nginx Config (`frontend/nginx.conf`):
```nginx
server {
    listen 80;
    
    location / {
        root /usr/share/nginx/html;
        index index.html index.htm;
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://backend:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### Root Docker Compose (`docker-compose.yml`):
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    restart: always
    ports:
      - "5000:5000"
    environment:
      - MONGO_URI=mongodb://mongodb:27017/chatbot_db
      - PORT=5000
    depends_on:
      - mongodb

  frontend:
    build: ./frontend
    restart: always
    ports:
      - "80:80"
    depends_on:
      - backend

  mongodb:
    image: mongo:5.0
    restart: always
    ports:
      - "27017:27017"
    volumes:
      - mongo-data:/data/db

volumes:
  mongo-data:
```

### 2. AWS EC2 Provisioning
1. Open the **AWS Console** and launch an EC2 instance (Ubuntu 22.04 LTS, t2.micro instance type is sufficient).
2. In the **Security Groups**, open the following inbound ports:
   - `22` (SSH from your IP)
   - `80` (HTTP from anywhere)
   - `443` (HTTPS from anywhere)
   - `5000` (Flask API if client connects directly)

### 3. Deploying via SSH
SSH into your instance and install Docker:
```bash
ssh -i "your-key.pem" ubuntu@your-ec2-ip

# Install Docker
sudo apt-get update
sudo apt-get install -y docker.io docker-compose

# Clone your repository
git clone https://github.com/your-username/CodeAlpha_Chatbot.git
cd CodeAlpha_Chatbot

# Launch the services
sudo docker-compose up -d --build
```
Your website chatbot will now be active at your EC2's public IP address on port 80.
