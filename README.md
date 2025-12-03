# ⚡ Energy Management System ⚡

This project is an Energy Management System that allows authenticated users to monitor and manage smart energy metering devices through a web interface. The system follows a microservices architecture, with containerized services orchestrated via **Docker Swarm** and Traefik as the reverse proxy/API gateway.

The architecture includes:
- **Asynchronous communication** using **RabbitMQ** for real-time data processing, hourly consumption aggregation, and event-driven synchronization
- **Load balancing** with consistent hashing for distributing device measurements across multiple monitoring replicas
- **WebSocket communication** for real-time notifications and AI-powered chatbot interactions
- **Docker Swarm deployment** with replicated services for high availability and scalability

---

## 📋 Contents

1.  [Architecture Overview](#🏛️-architecture-overview)
2.  [Features](#✨-features)
3.  [Technologies Used](#🛠️-technologies-used)
4.  [Prerequisites](#📋-prerequisites)
5.  [Configuration](#⚙️-configuration)
6.  [Getting Started](#🚀-getting-started)
7.  [Project Structure](#📁-project-structure)
8.  [API Documentation (Swagger UI)](#📚-api-documentation-swagger-ui)

---

## 🏛️ Architecture Overview

The system consists of several loosely coupled microservices deployed in Docker Swarm:

1.  **Frontend (Web Client):** A React-based single-page application providing the user interface with role-based access control, real-time notifications via WebSocket, and an AI-powered chatbot.
2.  **Traefik (API Gateway & Reverse Proxy):** The single entry point for all incoming requests. Configured for Docker Swarm mode to route traffic across replicated services.
3.  **Authentication Service:** Handles user registration and login, storing credentials securely and issuing JWT tokens.
4.  **User Management Service:** Provides CRUD operations for user profiles (like name and role).
5.  **Device Management Service:** Provides CRUD operations for smart energy metering devices and handles their assignment to users.
6.  **Databases:** Each backend service has its own dedicated PostgreSQL database for data persistence.
7.  **RabbitMQ (Message Broker):** Decouples data producers from consumers with two main exchanges: `sync_exchange` (entity events) and `data_exchange` (sensor data).
8.  **Device Data Simulator (Producer):** Simulates smart meter readings for multiple devices and publishes them to `load_balancer_queue`.
9.  **Load Balancer Service:** Uses **consistent hashing** (SHA1-based on device_id) to distribute measurements to dedicated ingestion queues (`ingestion_queue_1/2/3`) ensuring the same device always routes to the same monitoring replica.
10. **Monitoring Microservice (3 Replicas):** Each replica:
    * Consumes from its dedicated `ingestion_queue_X`
    * Aggregates sensor data into hourly totals
    * Detects overconsumption and sends alerts
    * Subscribes to `sync_exchange` for entity synchronization
    * Exposes REST API for historical chart data
11. **Communication Service:** Handles:
    * WebSocket connections for real-time client notifications
    * AI chatbot powered by Google Gemini API
    * Bidirectional chat between clients and admin

*(For a visual representation, see the Deployment Diagram provided separately)*

---

## ✨ Features

* **Role-Based Access Control:**
    * **Administrator:** Full CRUD operations on Users and Devices, device assignment, real-time chat with all clients
    * **Client:** View assigned devices, receive overconsumption alerts, chat with admin and AI assistant
* **JWT Authentication:** Secure login mechanism via the Authentication Service
* **Docker Swarm Deployment:** Production-ready orchestration with service replication and automatic load balancing
* **Load Balancing with Consistent Hashing:** Custom load balancer ensures same device_id always routes to same monitoring replica for data consistency
* **Service Replication:**
    * 3 Monitoring Service replicas for parallel data processing
    * 3 Communication Service replicas for handling WebSocket connections
    * Single Load Balancer instance distributing workload
* **Real-Time WebSocket Communication:**
    * Instant overconsumption notifications pushed to clients
    * Bidirectional chat between clients and admin
    * AI-powered chatbot using Google Gemini API
* **Asynchronous Data Processing:** RabbitMQ-based architecture with dedicated queues per replica
* **Event-Driven Synchronization:** Services maintain eventual consistency through RabbitMQ events
* **Data Aggregation:** Hourly consumption totals calculated from 10-minute interval measurements
* **Historical Consumption Charting:** Interactive line/bar charts for daily consumption analysis
---

## 🛠️ Technologies Used

* **Frontend:** React (TypeScript), WebSocket client
* **Backend Microservices:** Python 3.11 with FastAPI
* **Databases:** PostgreSQL 13 (4 separate instances)
* **API Gateway/Reverse Proxy:** Traefik v3.0 (Swarm mode)
* **Orchestration:** Docker Swarm (single-node with replicated services)
* **Containerization:** Docker with multi-stage builds
* **Database ORM:** SQLAlchemy
* **Frontend HTTP Client:** Axios
* **Backend HTTP Client:** HTTPX
* **Message Broker:** RabbitMQ 4 Management Alpine
* **RabbitMQ Client:** Pika (Python)
* **WebSocket:** FastAPI WebSocket support
* **AI Integration:** Google Gemini API (gemini-2.5-flash)
* **Frontend Charting:** Recharts
* **Load Balancing:** Custom consistent hashing (SHA1-based)
---

## 📋 Prerequisites

* [Docker](https://docs.docker.com/get-docker/) installed (Docker Desktop for Windows/Mac with Swarm enabled)
* Docker Swarm initialized (`docker swarm init`)
* Git (for cloning the repository)
* Minimum 4GB RAM for running all replicated services

---

## ⚙️ Configuration

The system is configured using environment variables set in the `docker-compose-swarm.yml` file. For a standard run, you **do not** need to modify these.

| Purpose | Env Var | Service | Default Value |
| :--- | :--- | :--- | :--- |
| DB User | `POSTGRES_USER` | All DBs | `postgres` |
| DB Password | `POSTGRES_PASSWORD` | All DBs | `123456789` |
| DB Name | `POSTGRES_DB` | All DBs | `auth_service`, `user_service`, `device_service`, `monitoring_service` |
| JWT Secret | `SECRET_KEY` | Auth, User, Device, Monitoring | (hidden in file) |
| JWT Algorithm | `ALGORITHM` | Auth, User, Device, Monitoring | `HS256` |
| Internal Key | `INTERNAL_API_KEY` | Auth, User, Device, Monitoring | (hidden in file) |
| Service URL | `USER_SERVICE_URL` | Auth Service | `http://user_service:8000` |
| Service URL | `DEVICE_SERVICE_URL`| User Service | `http://device_service:8000` |
| Broker Host | `RABBITMQ_HOST` | All Services | `rabbitmq` |
| Replica ID | `REPLICA_ID` | Monitoring, Communication | `{{.Task.Slot}}` (Swarm template) |
| Replica Count | `NUM_REPLICAS` | Load Balancer, Monitoring | `3` |
| Simulator CFG| `DEVICE_IDS` | Simulator | `1,2,3,4,5,6,7,8,9,10` |
| AI API Key | `GEMINI_API_KEY` | Communication Service | (configured in file) |
---

## 🚀 Getting Started

1.  **Clone the Repository:**
    ```bash
    git clone <your-repository-url>
    cd <repository-folder-name>
    ```

2.  **Initialize Docker Swarm (if not already done):**
    ```bash
    docker swarm init
    ```

3.  **Navigate to Backend Directory:**
    All Docker Swarm operations should be run from the backend directory.
    ```bash
    cd DS2025_30442_Robert_Gengiu_Assignment2_Backend
    ```

4.  **Deploy the Stack:**
    This command will build and deploy all services to the Swarm cluster.
    ```bash
    docker stack deploy -c docker-compose-swarm.yml swarm_ems_stack
    ```
    
    > **Note:** Docker Swarm will automatically:
    > - Create the overlay network (`swarm_ems_network`)
    > - Build images with the `build:` directive
    > - Create PostgreSQL databases (`auth_service`, `user_service`, `device_service`, `monitoring_service`)
    > - Replicate services as specified (3x monitoring_service, 3x communication_service)

5.  **Verify Deployment:**
    Check that all services are running:
    ```bash
    docker service ls
    ```
    You should see 13 services with replica counts like `1/1` or `3/3`.

6.  **Access the Application:**
    * **Frontend Application:** `http://localhost` (Traefik routes port 80)
    * **Traefik Dashboard:** `http://localhost:8080` (monitoring service routing)
    * **RabbitMQ Management:** `http://localhost:15672` (Login: `guest` / `guest`)
    * **WebSocket Connection:** `ws://localhost/communication/ws/{role=client}` (handled automatically by frontend)

7.  **Monitor Load Balancer:**
    View load balancing statistics:
    ```bash
    docker service logs -f swarm_ems_stack_load_balancer
    ```
    Every 10 messages, you'll see distribution across the 3 monitoring replicas.

8.  **Default Admin User:**
    * The first user registered is automatically assigned the `admin` role
    * Subsequent registrations receive `client` role by default

9.  **Updating Services:**
    After code changes, rebuild and update a specific service:
    ```bash
    docker build -t <service>:latest -f <service>/Dockerfile .
    docker service update --image <service>:latest --force swarm_ems_stack_<service>
    ```

10. **Stopping the Application:**
    Remove the entire stack:
    ```bash
    docker stack rm swarm_ems_stack
    ```
    To also remove persistent data volumes:
    ```bash
    docker volume rm swarm_ems_stack_auth_db_data swarm_ems_stack_device_db_data swarm_ems_stack_user_db_data swarm_ems_stack_monitoring_db_data
    ```

---

## 📁 Project Structure

```
├── DS2025_30442_Robert_Gengiu_Assignment2_Backend/
│   ├── auth_service/                  # Authentication service (1 replica)
│   │   ├── app/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── device_service/                # Device service (1 replica)
│   │   ├── app/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── user_service/                  # User service (1 replica)
│   │   ├── app/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── monitoring_service/            # Monitoring service (3 replicas)
│   │   ├── app/
│   │   │   ├── consumers.py           # Data consumer with REPLICA_ID support
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── communication_service/         # Communication service (1 replica)
│   │   ├── app/
│   │   │   ├── consumer.py            # Notification consumer
│   │   │   ├── websocket_manager.py   # WebSocket connection management
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── load_balancer/                 # Load balancer service (1 replica)
│   │   ├── app/
│   │   │   └── load_balancer.py       # Consistent hashing implementation
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── simulator/                     # Data simulator (1 replica)
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── simulator.py
│   │
│   ├── common/                        # Shared code (Auth utils, RabbitMQ client)
│   │   ├── __init__.py
│   │   ├── rabbitmq_client.py
│   │   └── utils.py
│   │
│   ├── traefik_config/                # Traefik v3 Swarm configuration
│   │   ├── traefik.yml                # Static configuration
│   │   └── dynamic_config/
│   │       └── dynamic_config.yml     # Dynamic routing rules
│   │
│   ├── logs/                          # Traefik log files
│   │
│   ├── docker-compose.yml             # Standard Docker Compose (development)
│   └── docker-compose-swarm.yml       # Docker Swarm stack file (production)
│
├── DS2025_30442_Robert_Gengiu_Assignment2_Frontend/
│   ├── frontend/                      # React frontend application
│   │    ├── public/                   # Static assets
│   │    ├── src/
│   │    │   ├── components/           # React components
│   │    │   ├── context/              # Auth context
│   │    │   ├── pages/                # Page components with WebSocket support
│   │    │   ├── services/             # API services
│   │    │   └── layouts/              # Layout components
│   │    ├── Dockerfile                # Multi-stage build (Node + Nginx)
│   │    ├── nginx.conf                # Nginx configuration
│   │    ├── package.json              # Dependencies
│   │    └── tsconfig.json             # TypeScript config
│   │ 
│   └── docker-compose.yml             # Frontend compose file
```

---

## 📚 API Documentation (Swagger UI)

Each FastAPI backend service provides automatic interactive API documentation. Access them via Traefik:

* **Auth Service:** `http://localhost/auth/docs`
* **User Service:** `http://localhost/users/docs`
* **Device Service:** `http://localhost/devices/docs`
* **Monitoring Service:** `http://localhost/monitoring/docs` (load balanced across 3 replicas)
* **Communication Service:** `http://localhost/communication/docs`

**How to Test Protected Endpoints:**

1.  Go to `http://localhost/auth/docs` and use `/auth/register` or `/auth/login`
2.  Copy the `access_token` from the response
3.  Click "Authorize" at the top of the Swagger page
4.  Enter `Bearer <your_token>` (e.g., `Bearer eyJ...`)
5.  Test protected endpoints (shown with lock icon)
6.  For internal-only endpoints, add `X-Internal-Secret` header with value from `docker-compose-swarm.yml`

**Testing Load Balancing:**

Monitor how device measurements are distributed across monitoring replicas:
```bash
# Watch load balancer logs
docker service logs -f swarm_ems_stack_load_balancer

# Check monitoring replica logs
docker service logs -f swarm_ems_stack_monitoring_service
```

**Testing WebSocket Communication:**

1. Login as a client in the frontend
2. Navigate to Chat page to test AI assistant and admin chat
3. Admin can see all connected clients and send messages
4. Trigger overconsumption to see real-time notifications

---