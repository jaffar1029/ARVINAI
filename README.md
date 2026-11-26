# ARVIN.AI - Personalized Agentic-RAG Upskilling Platform

![Build Status](https://img.shields.io/badge/build-passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![React](https://img.shields.io/badge/react-18.2-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688)
![AI Agents](https://img.shields.io/badge/AI%20Agents-LangGraph-orange)

> **Bridge your skill gap with AI-driven personalized learning paths, real-time assessments, and intelligent resource curation.**

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Architecture & System Design](#-architecture--system-design)
- [Technology Stack](#-technology-stack)
- [Features](#-features)
- [AI Agents & Workflow](#-ai-agents--workflow)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Database Schema](#-database-schema)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🔭 Overview

**ARVIN.AI** is a cutting-edge educational platform designed to help users bridge the gap between their current skills and their dream job roles. Unlike traditional learning management systems (LMS) that offer static courses, ARVIN.AI uses a sophisticated **Multi-Agent AI System** to analyze a user's profile, identify specific skill gaps, and generate a dynamic, week-by-week learning roadmap.

The platform integrates **Vector Search (RAG)** to curate high-quality learning resources from across the web and YouTube, ensuring that content is always relevant and up-to-date. With built-in features like **AI-generated assessments**, **rich-text note-taking**, and a **context-aware chat assistant**, ARVIN.AI provides a complete ecosystem for self-paced professional growth.

### Key Highlights

- ✨ **Personalized Roadmaps:** Tailored specifically to your skill gaps and time constraints.
- 🚀 **Agentic AI Workflow:** A graph of autonomous agents works together to plan your learning.
- 🎯 **Skill Gap Analysis:** Visual breakdown of what you know vs. what you need.
- 🧠 **Smart Assessments:** Quizzes generated on-the-fly to validate your progress.

---

## 🏗 Architecture & System Design

ARVIN.AI follows a modern **Client-Server Architecture** with a strong focus on micro-services and agentic workflows.

```mermaid
graph TD
    Client[React Frontend] <-->|REST/WS| API[FastAPI Backend]
    API <-->|Read/Write| DB[(PostgreSQL)]
    API <-->|Cache/Queue| Redis[(Redis)]
    API <-->|Vector Search| Chroma[(ChromaDB)]
    
    subgraph "AI Agent System (LangGraph)"
        Orchestrator --> QueryAgent
        QueryAgent --> GapAnalysisAgent
        GapAnalysisAgent --> RetrievalAgent
        RetrievalAgent --> WebSearchAgent
        WebSearchAgent --> ValidationAgent
        ValidationAgent --> RankingAgent
        RankingAgent --> RoadmapAgent
    end
    
    API <--> Orchestrator
    RetrievalAgent <--> Chroma
    WebSearchAgent <--> External[DuckDuckGo / YouTube API]
    RoadmapAgent <--> LLM[Gemini / Groq]
```

### Component Breakdown

1. **Frontend:** A responsive Single Page Application (SPA) built with React, Vite, and Tailwind CSS. It manages state using Zustand and communicates with the backend via Axios and WebSockets.
2. **Backend:** A high-performance FastAPI server that handles API requests, authentication, and orchestrates the AI agents.
3. **AI Engine:** Powered by **LangGraph**, this module coordinates multiple specialized agents to perform complex tasks like curriculum design and resource validation.
4. **Data Layer:**
   - **PostgreSQL:** Stores user data, learning paths, and progress.
   - **Redis:** Handles caching, session management, and WebSocket message brokering.
   - **ChromaDB:** Stores vector embeddings of learning resources for semantic search.

---

## 💻 Technology Stack

### Frontend

| Tech | Description |
| :--- | :--- |
| ![React](https://img.shields.io/badge/-React-61DAFB?logo=react&logoColor=white) | UI Library |
| ![Vite](https://img.shields.io/badge/-Vite-646CFF?logo=vite&logoColor=white) | Build Tool |
| ![Tailwind](https://img.shields.io/badge/-Tailwind_CSS-38B2AC?logo=tailwind-css&logoColor=white) | Styling |
| ![Zustand](https://img.shields.io/badge/-Zustand-orange) | State Management |
| ![Lucide](https://img.shields.io/badge/-Lucide_Icons-pink) | Iconography |

### Backend

| Tech | Description |
| :--- | :--- |
| ![FastAPI](https://img.shields.io/badge/-FastAPI-009688?logo=fastapi&logoColor=white) | Web Framework |
| ![Python](https://img.shields.io/badge/-Python-3776AB?logo=python&logoColor=white) | Core Language |
| ![SQLAlchemy](https://img.shields.io/badge/-SQLAlchemy-red) | ORM |
| ![LangChain](https://img.shields.io/badge/-LangChain-green) | LLM Framework |
| ![LangGraph](https://img.shields.io/badge/-LangGraph-blue) | Agent Orchestration |

### Infrastructure & AI

| Tech | Description |
| :--- | :--- |
| ![PostgreSQL](https://img.shields.io/badge/-PostgreSQL-336791?logo=postgresql&logoColor=white) | Primary Database |
| ![Redis](https://img.shields.io/badge/-Redis-DC382D?logo=redis&logoColor=white) | Caching & Pub/Sub |
| ![ChromaDB](https://img.shields.io/badge/-ChromaDB-purple) | Vector Database |
| ![Gemini](https://img.shields.io/badge/-Google_Gemini-blue) | Primary LLM |
| ![Groq](https://img.shields.io/badge/-Groq-orange) | High-Speed Inference |

---

## 🤖 AI Agents & Workflow

The core of ARVIN.AI is its **Agentic Workflow** (`backend/app/agents/agent_graph.py`), which mimics a human career counselor.

| Agent | Role | Description |
| :--- | :--- | :--- |
| **Query Understanding** | Analyst | Parses user intent, extracts learning goals, and identifies constraints. |
| **Skill Gap Analysis** | Strategist | Compares user's current skills with target role requirements to identify critical gaps. |
| **Retrieval** | Researcher | Fetches relevant learning resources from the local Vector DB. |
| **Web Search** | Explorer | Searches the live web (DuckDuckGo) if local resources are insufficient. |
| **Validation** | Auditor | Verifies that resource URLs are active and content is relevant. |
| **Ranking** | Judge | Ranks resources based on quality, difficulty, and relevance using LLM. |
| **Roadmap Generation** | Architect | Compiles everything into a structured, week-by-week learning plan. |

---

## ✨ Features

### 🗺️ Personalized Learning Paths

- **Dynamic Generation:** Creates a unique curriculum based on your specific skill gaps.
- **Milestone Tracking:** Breaks down long-term goals into manageable weekly tasks.
- **Resource Integration:** Embeds videos, articles, and tutorials directly into the roadmap.

### 📊 Skill Gap Analysis

- **Visual Dashboard:** See exactly what skills you are missing for your dream job.
- **Proficiency Tracking:** Updates your skill levels as you complete modules and pass assessments.

### 📝 Smart Assessments

- **AI-Generated Quizzes:** Generates infinite practice questions for any skill or topic.
- **Adaptive Difficulty:** Adjusts question complexity based on your performance.
- **Instant Feedback:** Detailed explanations for every answer.

### 💬 AI Chat Assistant

- **Context-Aware:** Knows your learning path and current progress.
- **RAG-Enabled:** Can answer technical questions using the platform's knowledge base.

### 📓 Rich Note-Taking

- **Integrated Editor:** Full-featured text editor (Tiptap) for taking study notes.
- **Export Options:** Save notes as PDF or Markdown.

---

## 🚀 Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL
- Redis Server

### 1. Clone the Repository

```bash
git clone https://github.com/vinay-arni20/ArvinAI-learning-platform.git
cd ArvinAI-learning-platform
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

### 4. Environment Configuration

Create a `.env` file in the `backend` directory:

```env
DATABASE_URL=postgresql://user:password@localhost/arvin_db
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your_super_secret_key
GEMINI_API_KEY=your_google_gemini_key
GROQ_API_KEY=your_groq_key
YOUTUBE_API_KEY=your_youtube_key
```

### 5. Database Migration

```bash
cd backend
alembic upgrade head
```

### 6. Run the Application

**Backend:**

```bash
uvicorn app.main:app --reload
```

**Frontend:**

```bash
npm run dev
```

---

## 📖 API Documentation

The API is documented using OpenAPI (Swagger). Once the backend is running, visit:
`http://localhost:8000/docs`

### Key Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/auth/login` | User authentication |
| `POST` | `/learning-paths/generate` | Trigger AI agent workflow |
| `GET` | `/learning-paths/me` | Get user's current roadmap |
| `POST` | `/assessments/generate` | Generate a new quiz |
| `GET` | `/skills/gap-analysis` | Get skill gap report |

---

## 🗄️ Database Schema

The database is normalized to support scalable user data and complex learning relationships.

- **Users:** Stores profile, target role, and auth data.
- **LearningPaths:** Links users to their generated roadmaps.
- **Milestones:** Individual steps/weeks in a learning path.
- **Skills:** Master list of skills and user proficiency levels.
- **LearningResources:** Curated content (videos, articles).
- **AssessmentAttempts:** History of quiz results.

---

## 📊 System Design & Architecture

### System Architecture

The platform is built on a robust microservices-inspired architecture, separating concerns between the frontend, backend API, and specialized AI services.

```mermaid
graph TB
    %% Styles
    classDef client fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1;
    classDef server fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20;
    classDef data fill:#fff8e1,stroke:#fbc02d,stroke-width:2px,color:#f57f17;
    classDef external fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c;
    classDef ai fill:#fff3e0,stroke:#e65100,stroke-width:2px,color:#bf360c;

    subgraph Client ["Frontend Layer"]
        direction TB
        UI[User Interface<br/>React + Tailwind]:::client
        Store[State Management<br/>Zustand]:::client
        API_Client[API Client<br/>Axios]:::client
    end

    subgraph Server ["Backend Layer"]
        direction TB
        API[API Gateway<br/>FastAPI]:::server
        Auth[Auth Service<br/>JWT]:::server
        
        subgraph Orchestration ["AI Orchestration"]
            AgentOrch[LangGraph Engine]:::ai
            Agents[[AI Agent Swarm]]:::ai
        end
    end

    subgraph Data ["Persistence Layer"]
        direction TB
        PG[(PostgreSQL<br/>User Data)]:::data
        Redis[(Redis<br/>Cache & PubSub)]:::data
        Chroma[(ChromaDB<br/>Vector Store)]:::data
    end

    subgraph External ["External Services"]
        LLM[LLM Providers<br/>Gemini / Groq]:::external
        YT[Content API<br/>YouTube]:::external
        Web[Search Engine<br/>DuckDuckGo]:::external
    end

    %% Connections
    UI --> Store
    Store --> API_Client
    API_Client <-->|REST / WebSocket| API
    
    API --> Auth
    API --> AgentOrch
    AgentOrch <--> Agents
    
    Agents <-->|Inference| LLM
    Agents <-->|Query| Web
    Agents <-->|Query| YT
    
    API <-->|Read/Write| PG
    API <-->|Cache| Redis
    Agents <-->|RAG Retrieval| Chroma
```

### AI Agents Workflow

The core intelligence of ARVIN.AI is driven by a sequential graph of specialized agents, each performing a specific cognitive task to generate the optimal learning path.

```mermaid
---
config:
  layout: dagre
  theme: neo
  look: classic
---
flowchart TB
 subgraph Analysis["Phase 1: Analysis"]
        QueryNode["Query Understanding"]
        GapNode["Skill Gap Analysis"]
  end
 subgraph Discovery["Phase 2: Discovery"]
        RetrievalNode["Vector Retrieval"]
        WebSearchNode["Web Search"]
        Check{"Resources Found?"}
  end
 subgraph Synthesis["Phase 3: Synthesis"]
        ValidationNode["Resource Validation"]
        RankingNode["Resource Ranking"]
        RoadmapNode["Roadmap Generation"]
  end
    Start(["User Request"]) --> QueryNode
    QueryNode --> GapNode
    GapNode --> RetrievalNode
    RetrievalNode --> Check
    Check -- No / Insufficient --> WebSearchNode
    Check -- Yes --> ValidationNode
    WebSearchNode --> ValidationNode
    ValidationNode --> RankingNode
    RankingNode --> RoadmapNode
    RoadmapNode --> End(["Final Learning Path"])

     QueryNode:::process
     GapNode:::process
     RetrievalNode:::process
     WebSearchNode:::external
     Check:::decision
     ValidationNode:::process
     RankingNode:::process
     RoadmapNode:::process
     Start:::start
     End:::output
    classDef start fill:#e1f5fe,stroke:#01579b,stroke-width:2px,color:#01579b,rx:10,ry:10
    classDef process fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px,color:#4a148c
    classDef decision fill:#fff9c4,stroke:#fbc02d,stroke-width:2px,color:#f57f17,rx:5,ry:5
    classDef output fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20,rx:10,ry:10
    classDef external fill:#eceff1,stroke:#546e7a,stroke-width:2px,stroke-dasharray: 5 5,color:#37474f
    style Check color:#000000
    style Analysis stroke:#000000
    style Discovery stroke:#000000
    style Synthesis stroke:#000000
```

### Database Schema

The application uses a relational database to manage users, learning paths, and educational content, with complex relationships supporting the personalized experience.

```mermaid
erDiagram
    User ||--o{ LearningPath : "has"
    User ||--o{ UserSkill : "has"
    User ||--o{ AssessmentAttempt : "attempts"
    
    LearningPath ||--o{ Milestone : "contains"
    
    JobRole ||--o{ User : "target for"
    
    User {
        int id PK
        string email
        string full_name
        string target_role
    }
    
    LearningPath {
        int id PK
        int user_id FK
        string status
        json roadmap
    }
    
    Milestone {
        int id PK
        int learning_path_id FK
        string skill_name
        boolean completed
    }
    
    UserSkill {
        int id PK
        int user_id FK
        string skill_name
        int proficiency
    }
    
    AssessmentAttempt {
        int id PK
        int user_id FK
        int score
        boolean passed
    }
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 📞 Contact

**Vinay Arni** - [GitHub](https://github.com/vinay-arni20)

Project Link: [https://github.com/vinay-arni20/ARVIN-AI](https://github.com/vinay-arni20/ARVIN-AI)
