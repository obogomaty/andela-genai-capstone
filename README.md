# 📚 Study Notes AI

An AI-powered study notes and Q&A system built with FastAPI backend and Streamlit frontend.

### Development Setup

1. **Clone the repository:**
   ```bash
   git clone <your-repo-url>
   cd study-notes-ai
   ```

## 🛠️ Development Setup

### Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) package manager

### Up and Running

1. Run `./dev.sh setup` to set up the development environment

2. Edit the .env files in both the backend and frontend directories as needed

3. Running the apps
  - Backend `./dev.sh run-backend`
  - Frontend `./dev.sh run-frontend`

## URLs

- Backend: http://localhost:8000
- Backend (OpenAPI Docs): http://localhost:8000/docs
- Frontend: http://localhost:8501

### Available Commands

Use the `dev.sh` script for easy development:

```bash
./dev.sh setup             # Sets up the development environment
./dev.sh run-frontend      # Run the frontend
./dev.sh run-backend       # Run the backend
./dev.sh test-frontend     # Run frontend tests
./dev.sh test-frontend-cov # Run frontend tests with coverage
./dev.sh test-backend      # Run backend tests
./dev.sh test-backend-cov  # Run backend tests with coverage
./dev.sh help              # Show this help message (default)
```


## 🏗️ Project Structure

```
study-notes-ai/
├── backend/                # FastAPI backend
│   ├── app/
│   │   ├── models/         # Database models
│   │   ├── routes/         # API routes
│   │   ├── services/       # Business logic
│   │   └── repositories/   # Data access layer
│   ├── tests/              # Backend tests
│   └── pyproject.toml      # Backend dependencies
├── frontend/               # Streamlit frontend
│   ├── app.py              # Main frontend app
│   ├── tests/              # Frontend tests
│   └── pyproject.toml      # Frontend dependencies
├── data/                   # Use directory to store data local to you
├── dev.sh                  # Development utility script
└── pyproject.toml          # Workspace configuration & common dependencies
```


## Add Project dependencies
Run `uv add <package_name>` at the root of the project, but if it is application specific, change to the app directory and run same command

For a development dependency, add the `--dev` as in `uv add --dev <package_name>`
