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

The React frontend is located in the `frontend-react/` directory and uses Vite as the build tool.

### Setting up React Frontend

1. **Navigate to the React frontend directory:**
   ```bash
   cd frontend-react
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```

4. **Open your browser and visit:** http://localhost:5173

### Available React Scripts

```bash
npm run dev      # Start development server
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint
```

### React Frontend Features

- ⚡ **Vite** - Fast build tool and dev server
- ⚛️ **React 19** - Latest React version
- 🎨 **Material-UI** - React component library
- 🔧 **ESLint** - Code linting and formatting
- 🎯 **TypeScript Support** - Type definitions included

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

### React Frontend Dependencies
Navigate to the `frontend-react/` directory and use npm:

```bash
cd frontend-react
npm install <package_name>        # For runtime dependencies
npm install --save-dev <package_name>  # For development dependencies
```

### Project Structure

```
study-notes-ai/
├── backend/           # FastAPI backend application
├── frontend/          # Streamlit frontend
├── frontend-react/    # React frontend (Vite + React 19)
├── common/            # Shared Python packages
├── data/              # Database and sample data
└── docs/              # Documentation
```

## 🛠️ Troubleshooting

### Database Issues

For missing table column(s), or other related issues, you can drop the related table(s). NOTE: No migration files yet.

#### Drop the table(s)

> Assumption: **SQLite** client installed.

```sh
sqlite3 ./data/db.sqlite3
```

```sql
DROP TABLE <table_name>;
```

#### Drop the database

You can alternatively delete the entire database in `data/db.sqlite3` and restart the backend.

### Missing Dependencies

Run `uv sync --all-packages`

### Missing environment variables

Check the `.env.example` file for the respective app

### React Frontend Issues

#### Port already in use
If port 5173 is already in use, Vite will automatically try the next available port (5174, 5175, etc.). Check the terminal output for the actual URL.

#### Node modules issues
If you encounter dependency issues:

```bash
cd frontend-react
rm -rf node_modules package-lock.json
npm install
```

#### Build issues
If the build fails, try clearing the Vite cache:

```bash
cd frontend-react
npm run build -- --force
```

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

