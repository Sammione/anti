# Antigravity-Dev: Autonomous AI Software Engineer

Antigravity-Dev is a production-ready AI agent designed to function as an autonomous developer within your team. It can understand natural language, modify code, run tests, and manage the Git workflow (branching, pushing, and PRs).

## 🚀 Key Features
- **LangGraph Orchestration**: Uses a state-machine approach for planning and self-correction.
- **Docker Sandbox**: All code is executed and tested in a secure, isolated container.
- **Git & GitHub Integration**: Automated branch management and Pull Request creation.
- **Clean UI**: Modern Vite + React dashboard for monitoring agent activities.

## 🏗 System Architecture

1. **User Request**: Instructions sent via the React Frontend.
2. **Planner Agent**: Breaks the task into granular engineering steps.
3. **Coder Agent**: Modifies the local cloned repository based on the plan.
4. **Tester Agent**: Executes the sandbox environment (Docker) to run tests/linting.
5. **Iteration Loop**: If tests fail, the Coder agent receives the error logs and fixes the code (up to 3 attempts).
6. **PR Agent**: Once tests pass, the agent pushes to GitHub and opens a Pull Request.

## 🛠 Setup Instructions

### 1. Prerequisites
- Python 3.11+
- Node.js & npm
- Docker (running)
- GitHub Personal Access Token (with `repo` permissions)
- OpenAI API Key

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your keys
python app/main.py
```

### 3. Sandbox Setup
Build the Docker image that the agent will use for testing:
```bash
cd docker
docker build -t ai-dev-sandbox .
```

### 4. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 🔒 Security & Scalability
- **Security**: The agent never pushes directly to `main`. It uses a sandbox for execution to prevent malicious code escalation on the host. Secrets are managed via environment variables.
- **Scalability**: Can be extended to a **Multi-Agent Architecture** where specialized agents handle Frontend, Backend, and DevOps separately. 
- **CI/CD**: Easily integrates with GitHub Actions by triggering via webhooks.

## 📝 Example Commands
- "Add JWT authentication to the login endpoint."
- "Refactor the user service to use a repository pattern."
- "Fix failing unit tests in the payment module."
