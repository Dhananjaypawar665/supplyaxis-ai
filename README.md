# SupplyAxis AI

### Agentic Logistics & Supply Chain Intelligence Platform

An end-to-end AI-powered logistics management platform integrating
multi-agent orchestration, route optimization, cloud-native storage
and automated DevOps deployment.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Google ADK](https://img.shields.io/badge/Google-ADK-4285F4)
![AWS](https://img.shields.io/badge/AWS-Cloud-FF9900)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939)
![Tests](https://img.shields.io/badge/Tests-28%20Passed-success)

## Live Application

**Production URL:** https://43.205.86.8

Hosted on AWS EC2 in the Mumbai region (ap-south-1).

The application requires operator authentication.
Authorized reviewers can obtain credentials directly from the developer.

Availability depends on the EC2 instance running and the TLS
certificate remaining valid.

---


## Project Screenshots

### Production Logistics Dashboard

Cloud-hosted logistics command center with shipment
management, operational metrics and DynamoDB integration.

![Production Dashboard](docs/screenshots/01-production-dashboard.png)

### AI Copilot and Route Intelligence

Live multi-agent execution, shipment analysis,
route optimization and delivery risk assessment.

![AI Copilot](docs/screenshots/02-ai-copilot-route-analysis.png)

### Automated Jenkins CI/CD

Successful pipeline automatically triggered by an SCM change.

![Jenkins Pipeline](docs/screenshots/03-automated-jenkins-pipeline.png)

### AWS DynamoDB Integration

Persistent shipment records stored in the AWS cloud.

![DynamoDB](docs/screenshots/04-dynamodb-records.png)

---

## Problem Statement

Logistics teams need a centralized system to manage shipments,
evaluate delivery risks, estimate transportation costs and
make informed operational decisions.

Traditional manual workflows make it difficult to:

- Identify shipments at risk of missing deadlines.
- Compare available transportation routes.
- Maintain consistent shipment records.
- Estimate delivery time and transportation cost.
- Convert operational data into actionable recommendations.

SupplyAxis AI addresses these challenges through a unified
logistics dashboard and a tool-enabled multi-agent AI system.

## Key Features

- Shipment registration and status management
- Centralized logistics command center
- Dijkstra shortest-path route optimization
- Rule-based delivery risk assessment
- Transportation cost and ETA estimation
- Persistent delivery plan management
- Four collaborative AI agents
- Natural-language logistics Copilot
- Visible agent execution traces
- Dark and light interface themes
- Operator authentication
- API request rate limiting
- Persistent AWS DynamoDB storage
- Automated Jenkins CI/CD pipeline
- Public HTTPS deployment

---

## System Architecture

```mermaid
flowchart TD
    User[User / Logistics Operator]
    User -->|HTTPS 443| Nginx[Nginx Reverse Proxy]

    subgraph AWS[AWS Cloud - Mumbai]
        subgraph EC2[Amazon EC2]
            Nginx -->|Private Port 8000| Docker

            subgraph Docker[SupplyAxis Docker Container]
                React[React Frontend]
                API[FastAPI Backend]
                ADK[Google ADK Agent System]
                Tools[Logistics Tools]
                React --> API
                API --> ADK
                API --> Tools
                ADK --> Tools
            end

            Jenkins[Jenkins CI/CD]
        end

        ECR[Amazon ECR]
        DB[(Amazon DynamoDB)]
        IAM[EC2 IAM Role]

        Jenkins --> ECR
        ECR --> Docker
        Tools <--> DB
        IAM -. Authorization .-> Jenkins
        IAM -. Authorization .-> Tools
    end

    GitHub[GitHub Repository] --> Jenkins
    ADK <--> Gemini[Google Gemini API]
    LE[Let's Encrypt] --> Nginx
    Admin[Developer] -->|SSM Tunnel| Jenkins
```

The React frontend and FastAPI backend are packaged together
using a multi-stage Docker build.

Nginx terminates HTTPS traffic and forwards application requests
to the private Docker service.

Jenkins is administered through AWS Systems Manager Session
Manager instead of exposing its management port publicly.

---

## Multi-Agent Architecture

SupplyAxis uses Google Agent Development Kit (ADK) and Gemini
to coordinate four specialized agents.

```mermaid
flowchart TD
    U[User Request] --> R[SupplyAxis Root Agent]

    R --> S[Shipment Management Agent]
    R --> O[Route Optimization Agent]
    R --> A[Logistics Analytics Agent]

    S --> ST[Shipment Tools]
    O --> RT[Route Planning Tools]
    A --> AT[Analytics Tools]

    ST <--> DB[(Storage Layer)]
    RT <--> DB
    AT --> DB
```

### Agent Responsibilities

| Agent | Responsibility |
|---|---|
| Root Agent | Request understanding, orchestration and delegation |
| Shipment Agent | Register, retrieve and manage shipment records |
| Route Agent | Route calculation, ETA, cost and delivery plans |
| Analytics Agent | Shipment summaries, risk analysis and recommendations |

Agents use application tools to retrieve and process records
instead of relying exclusively on language model knowledge.

Execution traces expose agent transfers and tool calls to the user.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI, Uvicorn |
| AI Framework | Google ADK |
| Language Model | Gemini 3.5 Flash-Lite |
| Route Algorithm | NetworkX, Dijkstra |
| Cloud Platform | Amazon Web Services |
| Compute | Amazon EC2 |
| Database | Amazon DynamoDB |
| Container Registry | Amazon ECR |
| Containerization | Docker, Multi-stage Builds |
| CI/CD | Jenkins |
| Version Control | Git, GitHub |
| Reverse Proxy | Nginx |
| TLS Certificates | Let's Encrypt, Certbot |
| Secure Administration | AWS Systems Manager |
| Testing | Pytest |

---

## Route Optimization

SupplyAxis represents supported cities as nodes in a weighted
graph. Edges represent simulated transportation routes.

Dijkstra's algorithm identifies the shortest available path
between the origin and destination.

### Supported Cities

- Nashik
- Pune
- Mumbai
- Surat
- Sangamner

### Example Route

```mermaid
flowchart LR
    N[Nashik] -->|70 km| S[Sangamner]
    S -->|120 km| P[Pune]
    N -->|210 km| P
```

Optimized route:

Nashik → Sangamner → Pune

- Direct route distance: 210 km
- Optimized route distance: 190 km
- Distance saved: 20 km
- Theoretical distance reduction: 9.52%

These values come from the project's simulated route network,
not real-world GPS or live traffic measurements.

### ETA Calculation

    Base travel time = Distance / Assumed average speed
    Final ETA = Base travel time + Recorded delay

Default assumed speed: 50 km/h.

### Transportation Cost

    Estimated cost = Distance × Cost per kilometer

Default cost: INR 22/km.

### Risk Classification

| Risk | Condition |
|---|---|
| HIGH | Final ETA exceeds delivery deadline |
| MEDIUM | Final ETA reaches at least 80% of deadline without exceeding it |
| LOW | Final ETA is below 80% of deadline |

Delivered shipments are excluded from active delay-risk calculations.

---

## Production Demonstration

The following scenario was tested using the deployed application:

| Parameter | Result |
|---|---|
| Cargo | Pharmaceutical Products |
| Weight | 750 kg |
| Origin | Nashik |
| Destination | Pune |
| Optimized route | Nashik → Sangamner → Pune |
| Distance | 190 km |
| Base travel time | 3.8 hours |
| Recorded delay | 2 hours |
| Final ETA | 5.8 hours |
| Delivery deadline | 4 hours |
| Estimated deadline breach | 1.8 hours |
| Transportation cost | INR 4,180 |
| Risk | HIGH |

The AI Copilot successfully retrieved shipment information,
executed route-planning tools and returned structured recommendations.

The final ETA includes the recorded delay exactly once.

---

## Cloud Data Architecture

SupplyAxis supports two storage modes:

- Local JSON storage for development and testing.
- Amazon DynamoDB for cloud deployments.

### DynamoDB Tables

| Table | Partition Key | Key Type |
|---|---|---|
| supplyaxis-shipments | shipment_id | String |
| supplyaxis-delivery-plans | plan_id | String |

```mermaid
flowchart TD
    A[FastAPI and Agent Tools] --> B[Storage Abstraction]
    B --> C{Storage Mode}
    C -->|Development| D[Local JSON Files]
    C -->|Production| E[Amazon DynamoDB]
    E --> F[Shipments Table]
    E --> G[Delivery Plans Table]
```

Cloud shipment and delivery plan records are stored separately
from the application container.

This design allows records to survive container replacement.

Sample shipment initialization uses conditional writes to
avoid overwriting existing records.

---

## CI/CD Pipeline

The Jenkins pipeline is defined in the version-controlled
Jenkinsfile.

```mermaid
flowchart TD
    A[Git Push to Main] --> B[SCM Polling]
    B --> C[Checkout Repository]
    C --> D[Run Automated Tests]
    D --> E{Tests Passed?}
    E -->|No| F[Stop Pipeline]
    E -->|Yes| G[Build Production Docker Image]
    G --> H[Publish Versioned Image to ECR]
    H --> I[Pull Image from ECR]
    I --> J[Replace Application Container]
    J --> K[Health and Authentication Checks]
    K --> L{Deployment Healthy?}
    L -->|Yes| M[Successful Deployment]
    L -->|No| N[Attempt Previous Container Restoration]
```

### Pipeline Capabilities

- Automatic source change detection
- Reproducible container builds
- Automated quality gates
- Versioned Docker image publishing
- IAM-based AWS authentication
- Secure credential injection
- Automated application deployment
- Health and authentication smoke tests
- Basic rollback mechanism

The pipeline polls the Git repository approximately every
two minutes.

Automatic SCM-triggered deployment has been verified.
Closely spaced commits may be combined by SCM polling.

The rollback mechanism is implemented but has not been
fully validated through deliberate production failure testing.

---

## Security

The project implements the following security controls:

- HTTPS encrypted public application access
- Let's Encrypt TLS certificates
- HTTP-to-HTTPS redirection
- Operator authentication
- Minimum 16-character operator password
- Jenkins Credentials Binding
- EC2 IAM role-based AWS access
- Repository-scoped ECR permissions
- DynamoDB table-scoped permissions
- Private application and Jenkins management ports
- SSM-based administrative access
- Non-root application container user
- AI Copilot request rate limiting
- Cross-origin mutation protection
- No hardcoded API keys or passwords in source code

Public inbound access is limited to the required web ports.

The application uses a single-operator demonstration
authentication model, not a multi-tenant enterprise identity system.

Deployment credentials must be shared privately with
authorized reviewers.

---

## Repository Structure

```text
supplyaxis-ai/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── copilot.py
│   │   └── security.py
│   ├── requirements.in
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── Copilot.jsx
│   │   ├── main.jsx
│   │   ├── aurora-glass.css
│   │   ├── copilot.css
│   │   └── styles.css
│   ├── package.json
│   └── vite.config.js
├── supplyaxis_ai/
│   ├── root_agent.yaml
│   ├── shipment_agent.yaml
│   ├── route_agent.yaml
│   ├── analytics_agent.yaml
│   ├── logistics_tools.py
│   ├── shipment_ops.py
│   └── storage.py
├── data/
│   └── shipments.json
├── tests/
│   ├── test_api.py
│   ├── test_copilot.py
│   ├── test_security.py
│   └── test_shipments.py
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── Jenkinsfile
└── README.md
```

---

## Local Development

### Prerequisites

- Git
- Python 3.12
- Node.js 24
- npm
- Gemini API key
- Docker (optional for container-based execution)

### 1. Clone Repository

```bash
git clone https://github.com/Dhananjaypawar665/supplyaxis-ai.git
cd supplyaxis-ai
```

### 2. Configure Python Environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

### 3. Configure Environment Variables

```bash
cp .env.example .env
```

Edit the .env file and configure your Gemini API key.

For local development, use:

```dotenv
APP_ENV=development
STORAGE_BACKEND=local
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=your_gemini_api_key
AWS_REGION=ap-south-1
```

Never commit the actual .env file.

### 4. Start Backend

```bash
source .venv/bin/activate

STORAGE_BACKEND=local python -m uvicorn \
backend.app.main:app --host 127.0.0.1 --port 8001
```

### 5. Start Frontend

In a separate terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173.

### 6. Optional ADK Development Interface

From the repository root:

```bash
source .venv/bin/activate

STORAGE_BACKEND=local adk web \
--host 127.0.0.1 --port 8000
```

Open http://localhost:8000 and select supplyaxis_ai.

---

## Docker Execution

Build the production image:

```bash
docker build --target production \
-t supplyaxis-ai:local .
```

Run the container in local development mode:

```bash
docker run -d \
--name supplyaxis-local \
--env-file .env \
-e APP_ENV=development \
-e STORAGE_BACKEND=local \
-p 127.0.0.1:8002:8000 \
supplyaxis-ai:local
```

Open http://localhost:8002.

Verify health:

```bash
curl http://localhost:8002/api/health
```

Local container records are not guaranteed to survive
container deletion unless persistent local storage is configured.
The deployed cloud application uses DynamoDB instead.

---

## Cloud Deployment Configuration

The deployed environment uses:

```dotenv
APP_ENV=production
STORAGE_BACKEND=dynamodb
AWS_REGION=ap-south-1
SHIPMENTS_TABLE=supplyaxis-shipments
PLANS_TABLE=supplyaxis-delivery-plans
GOOGLE_GENAI_USE_VERTEXAI=FALSE
```

The following sensitive values are supplied by Jenkins
Credentials Binding:

- GOOGLE_API_KEY
- SUPPLYAXIS_OPERATOR_USER
- SUPPLYAXIS_OPERATOR_PASSWORD

### Jenkins Credential IDs

| Credential ID | Type |
|---|---|
| gemini_api_key | Secret text |
| supplyaxis_operator | Username with password |

AWS authentication is supplied through the EC2 instance role,
not permanent AWS access keys.

The AWS infrastructure and Nginx configuration were
provisioned separately from the application pipeline.

---

## API Overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Application health |
| GET | /api/cities | Supported cities |
| GET | /api/dashboard | Logistics dashboard summary |
| GET | /api/shipments | List shipments |
| GET | /api/shipments/{id} | Shipment details |
| POST | /api/shipments | Create shipment |
| PATCH | /api/shipments/{id}/status | Update shipment status |
| GET | /api/routes/{id} | Calculate route |
| POST | /api/plans/{id} | Save delivery plan |
| GET | /api/plans | Retrieve delivery plans |
| POST | /api/copilot/chat | AI Copilot interaction |

Production endpoints require operator authentication,
except the GET health endpoint.

---

## Automated Testing

```bash
APP_ENV=development STORAGE_BACKEND=local \
python -m pytest tests/ -q
```

### Verified Test Results

| Test Category | Passing Tests |
|---|---:|
| Shipment operations | 9 |
| Backend API | 9 |
| AI Copilot integration | 3 |
| Security | 7 |
| **Total** | **28** |

Latest local verification:

    28 passed, 4 warnings in 1.83s

The warnings relate to deprecated Google ADK configuration
classes and do not represent failed tests.

### Cloud Verification

| Verification | Status |
|---|---|
| Docker image build | Passed |
| ECR image publishing | Passed |
| EC2 container deployment | Passed |
| Public HTTPS connection | Passed |
| Production authentication | Passed |
| DynamoDB sample-data initialization | Passed |
| Cloud shipment creation | Passed |
| Delivery plan creation and retrieval | Passed |
| Live AI Copilot execution | Passed |
| Automatic SCM-triggered deployment | Passed |
| Post-redeployment shipment retrieval | Passed |
| Full shipment and plan ID persistence check | Pending final verification |
| Certificate renewal dry-run | Pending final verification |

---

## Engineering Challenges

### Secure Cloud Authentication

Used an EC2 IAM role to authorize ECR and DynamoDB
operations without embedding AWS access keys.

### Application Data Persistence

Separated application execution from cloud data storage
using DynamoDB.

### Automated Deployment

Integrated source control, automated tests, Docker builds,
container registry publishing and deployment through Jenkins.

### AI Response Accuracy

Improved agent instructions to preserve numerical tool results,
avoid counting recorded delays twice, use readable route
formatting and distinguish simulated data from live information.

### Secure Public Access

Configured Nginx, an Elastic IP and a trusted Let's Encrypt
IP-address certificate to provide HTTPS without purchasing
a custom domain.

---

## Current Limitations

- Routing uses a simulated weighted graph.
- Live GPS, traffic and weather integrations are not implemented.
- ETA and costs use configurable model assumptions.
- Risk assessment is rule-based rather than a trained
  machine learning prediction model.
- Shipment status is recorded rather than tracked through GPS.
- Chat sessions use temporary application memory.
- Authentication supports a single demonstration operator.
- The deployment uses one EC2 instance without high availability.
- SCM polling may combine closely spaced Git pushes.
- AWS infrastructure is not yet managed through Infrastructure as Code.
- Short-lived TLS certificates require reliable automatic renewal.

---

## Future Scope

- Live GPS and traffic integration
- Dynamic route recalculation
- Machine learning-based ETA prediction
- Multi-user authentication and role-based access
- CloudWatch monitoring and centralized logging
- Terraform-based infrastructure provisioning
- Event-driven GitHub webhooks
- Container orchestration and horizontal scaling
- Persistent AI conversation history
- Integration with enterprise logistics platforms

---

## Project Learnings

This project demonstrates practical implementation of:

- Linux server administration
- Git-based development workflows
- Agentic AI orchestration
- REST API development
- Full-stack application integration
- Docker multi-stage builds
- Automated testing and quality gates
- Jenkins CI/CD pipelines
- AWS compute, storage and IAM
- Container registry management
- HTTPS reverse proxy configuration
- Cloud data persistence
- Production troubleshooting

---

## Developer

**Dhananjay Deepak Pawar**

Computer Engineering Student |
Cloud & DevOps Enthusiast

GitHub: https://github.com/Dhananjaypawar665

Built as a practical Agentic AI and Cloud DevOps capstone
project, combining software engineering, intelligent
automation and cloud deployment.

---

*Believe in yourself — you can do whatever you want.*
