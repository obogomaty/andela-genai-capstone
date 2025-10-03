# 📚 Study Notes AI

An AI-powered study notes and Q&A system built with FastAPI backend and React frontend.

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
- Node.js 18+ (for React frontend)
- npm (comes with Node.js)

### Up and Running

1. Run `./dev.sh setup` to set up the development environment

2. Edit the `.env` files in both the backend and frontend directories as needed

3. Running the apps

- Backend `./dev.sh run-backend`
- Frontend (Streamlit) `./dev.sh run-frontend` (in a separate terminal)
- React Frontend (see React Frontend section below)

## URLs

- Backend: http://localhost:8000
- Backend: (OpenAPI Docs): http://localhost:8000/docs
- Frontend (Streamlit): http://localhost:8501
- React Frontend: http://localhost:5173

## 🚀 React Frontend Setup

The Next.js frontend is located in the [frontend-nextjs](./frontend-nextjs/) directory.

### Setting up Next frontend

1. **Navigate to the React frontend directory:**
   ```bash
   cd frontend-nextjs
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```

4. **Open your browser and visit:** http://localhost:3000

### Available React Scripts

```bash
npm run dev      # Start development server
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint
```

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

## Add Project dependencies

### Backend Dependencies
Run `uv add <package_name>` at the root of the project, but if it is application specific, change to the app directory and run same command

For a development dependency, add the `--dev` as in `uv add --dev <package_name>`

### Project Structure

```
study-notes-ai/
├── backend/           # FastAPI backend application
├── frontend/          # Streamlit frontend
├── frontend-nextjs/    # React frontend (Vite + React 19)
├── common/            # Shared Python packages
├── data/              # Database and sample data
└── docs/              # Documentation
```

## 🛠️ Troubleshooting

Having issues? Head over to [troubleshooting.md](docs/troubleshooting.md).

#### Hot reload not working
Ensure your firewall isn't blocking the Vite dev server. You can also try running with explicit host binding:

```bash
npm run dev -- --host


## Running Ollama Locally

Follow this step-by-step guide to install and run Ollama on Linux. The guide includes instructions to:

- Install Ollama
- Pull the embedding and LLM models used in this repo (from `.env.example`)
- Start the Ollama server
- Run a quick test to verify it’s working

 See the full guide here: [Running Ollama Locally](guides/running-ollama.md)
