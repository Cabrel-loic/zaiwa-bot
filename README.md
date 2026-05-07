# Zaiwa Chat

A real-time chat application built with Django, Django Channels, and Tailwind CSS. Features include user authentication, WebSocket-powered messaging, and a modern responsive UI.

## Features

- **User Authentication** — Sign up, login, and logout functionality
- **Real-time Messaging** — WebSocket-powered chat using Django Channels
- **Chat Rooms** — Create, manage, and delete chat rooms
- **Responsive Design** — Modern UI built with Tailwind CSS v4
- **Message Telemetry** — Track message response times for analytics

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 6.0 + Django Channels |
| ASGI Server | Daphne |
| Database | SQLite (default) |
| Frontend | Tailwind CSS v4 |
| Package Manager (Python) | uv |
| Package Manager (JS) | pnpm |

## Prerequisites

- **Python 3.11+** — Required for Django 6.0
- **Node.js 18+** — For Tailwind CSS build
- **pnpm** — JavaScript package manager. npm can still go
- **uv** — Python package manager
- **ollama** — For model installation

## Setup

### 1. Clone and navigate to the project

```bash
cd deepseek_chat
```

### 2. Set up Python environment with uv

```bash
# Create and activate virtual environment
uv venv
source .venv/bin/activate  # Linux/macOS
# On Windows: .venv\Scripts\activate

# Install dependencies
uv sync
```

### 3. Set up environment variables

Copy the example environment file and configure it:

```bash
# Linux/macOS
cp env.local .env

# Windows (PowerShell)
Copy-Item env.local .env
```

Edit `.env` and set your values. See `env.local` for all available options.

### 4. Set up frontend dependencies

```bash
# Install Node.js packages with pnpm
pnpm install
```

### 5. Run database migrations

```bash
python manage migrate
```

### 6. Start the development server

```bash
# Run both Django and Tailwind CSS watcher
python manage runserver
```

The app will be available at `http://localhost:8000`.

For development with auto-rebuilding Tailwind CSS:

```bash
# Terminal 2: Watch CSS changes
pnpm dev

## License

ISC"# zaiwa-bot" 
