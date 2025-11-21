# AI Multi-Bot Chatroom

A sophisticated chatroom application where multiple specialized AI bots can participate in conversations. Built with Flask, HTMX, Tailwind CSS, and powered by Ollama for local AI inference.

## Features

- 🤖 **Multiple Specialized Bots**: EmailBot, CodeBot, AccountingBot, and JokeBot
- 🧠 **Intelligent Routing**: Hidden RouterBot automatically selects the best bot for each message
- 💬 **Multiple Conversations**: Create and manage multiple chat channels
- 🎨 **Modern UI**: Beautiful interface built with Tailwind CSS
- ⚡ **Real-time Updates**: Powered by HTMX for seamless interactions
- 🐳 **Containerized**: Easy deployment with Docker Compose
- 🔧 **Customizable**: Create custom bots with your own system prompts

## Prerequisites

- Docker Desktop (or Docker + Docker Compose)
- Git

## Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd chat-ai
```

### 2. Start the Application

```bash
docker-compose up --build
```

This command will:
- Build the Flask application container
- Pull and start the Ollama container
- Set up the SQLite database
- Seed default bots
- Start the web server on http://localhost:5000

### 3. Pull the AI Model

On first run, you'll need to pull the AI model. In a new terminal, run:

```bash
docker-compose exec ollama ollama pull tinyllama
```

Alternatively, you can use other lightweight models:
```bash
docker-compose exec ollama ollama pull phi
```

### 4. Access the Application

Open your browser and navigate to:
```
http://localhost:5000
```

## Usage

### Chatting with Bots

1. Type your message in the input field at the bottom
2. Press "Send" or hit Enter
3. The RouterBot will automatically select the most appropriate bot to respond
4. The selected bot will generate and display a response

### Managing Conversations

- **Create New Conversation**: Click the "+ New Conversation" button in the left sidebar
- **Switch Conversations**: Click on any conversation in the left sidebar
- Each conversation maintains its own message history and bot assignments

### Managing Bots

#### Add Existing Bots
1. Click the "Add Bot" button in the right sidebar
2. Select a bot from the available list
3. The bot will be added to the current conversation

#### Create Custom Bots
1. Click "Create Custom Bot" in the right sidebar
2. Enter:
   - **Bot Name**: A unique name for your bot
   - **System Prompt**: Instructions that define the bot's personality and expertise
   - **Model**: Choose from available Ollama models
3. Click "Create"
4. Your bot is now available to add to conversations

#### Remove Bots
- Click the "X" button on any bot in the right sidebar to remove it from the current conversation

### Available Default Bots

- **EmailBot**: Specializes in email writing and professional correspondence
- **CodeBot**: Expert in programming, debugging, and technical questions
- **AccountingBot**: Handles calculations, financial questions, and accounting
- **JokeBot**: Provides humor, jokes, and entertainment
- **RouterBot**: (Hidden) Intelligently routes messages to the appropriate bot

## Architecture

### Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: HTMX + Hyperscript + Tailwind CSS
- **Database**: SQLite
- **AI Engine**: Ollama (local LLM inference)
- **Containerization**: Docker + Docker Compose

### Project Structure

```
chat-ai/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models.py                # Database models
│   ├── routes.py                # HTMX endpoints
│   ├── database.py              # DB initialization
│   └── services/
│       ├── ollama_service.py    # Ollama API integration
│       └── router_service.py    # Message routing logic
├── templates/
│   ├── base.html                # Base template with HTMX/Hyperscript/Tailwind
│   ├── index.html               # Main chatroom UI
│   └── partials/
│       ├── conversation_view.html    # Full conversation (messages + form)
│       ├── messages.html             # Message list container
│       ├── message.html              # Individual message component
│       ├── bot_list.html             # Bot management list
│       ├── conversation_list.html    # Conversation sidebar
│       ├── add_bot_modal.html        # Add bot modal
│       ├── create_bot_modal.html     # Create bot modal
│       └── new_conversation_modal.html  # New conversation modal
├── static/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml               # Black configuration
├── .flake8                      # Flake8 configuration
├── Makefile                     # Development commands
├── run.py
├── README.md
└── CLAUDE.md                    # Development guide
```

### Database Schema

**Conversations**
- id, name, created_at

**Bots**
- id, name, system_prompt, model, is_router, created_at

**Messages**
- id, conversation_id, bot_id, content, is_bot, timestamp

**ConversationBots** (Junction Table)
- conversation_id, bot_id

## Configuration

### Environment Variables

You can customize the application by creating a `.env` file:

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
OLLAMA_HOST=http://ollama:11434
OLLAMA_MODEL=tinyllama
DATABASE_URI=sqlite:///chatroom.db
```

### Using Different Models

To use a different Ollama model:

1. Pull the model:
```bash
docker-compose exec ollama ollama pull <model-name>
```

2. Update the model in the bot settings via the UI, or modify the `OLLAMA_MODEL` environment variable

Popular lightweight models:
- `tinyllama` (1.1B parameters, very fast)
- `phi` (2.7B parameters, good balance)
- `llama2` (7B parameters, higher quality)

## Development

### Running Locally (Without Docker)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start Ollama separately (or modify `OLLAMA_HOST` to point to your Ollama instance)

3. Run the Flask app:
```bash
python run.py
```

### Making Changes

The Docker setup includes volume mounting, so changes to Python files will automatically reload the Flask development server.

### Code Quality

This project uses Black for code formatting and Flake8 for linting to maintain code quality.

#### Format Code

```bash
# Format all Python files with Black
black .

# Check formatting without making changes
black --check .

# Format specific file
black app/routes.py
```

#### Lint Code

```bash
# Run Flake8 linter
flake8

# Check specific directory
flake8 app/
```

#### Using Make Commands

```bash
# Format code
make format

# Run linter
make lint

# Check both formatting and linting
make check

# Install/update dependencies
make install
```

#### Pre-commit Setup (Recommended)

To automatically format and lint before commits:

```bash
# Install pre-commit (one-time)
pip install pre-commit

# Install git hooks
pre-commit install

# Run manually on all files
pre-commit run --all-files
```

#### Code Style Guidelines

- **Line Length**: 88 characters (Black's default)
- **Docstrings**: Google style convention
- **Import Order**: Standard library → Third party → Local (managed by isort)
- **Complexity**: Maximum cyclomatic complexity of 10

## Troubleshooting

### Ollama Connection Issues

If you see "Error: Unable to connect to AI service":

1. Ensure Ollama container is running:
```bash
docker-compose ps
```

2. Check Ollama logs:
```bash
docker-compose logs ollama
```

3. Verify the model is pulled:
```bash
docker-compose exec ollama ollama list
```

### Database Issues

To reset the database:

```bash
docker-compose down
docker-compose up --build
```

## HTMX Endpoints

All endpoints are designed for HTMX and return HTML partials:

- `GET /` - Main chatroom interface (full page)
- `POST /conversations` - Create new conversation (returns conversation list)
- `GET /conversations/<id>/view` - Get conversation view (messages + form)
- `GET /conversations/<id>/messages` - Get messages partial
- `POST /conversations/<id>/message` - Send message (returns bot response)
- `POST /bots` - Create a new bot (triggers page reload)
- `GET /conversations/<id>/bots` - Get bots in conversation
- `POST /conversations/<id>/bots/<bot_id>` - Add bot to conversation (returns bot list)
- `DELETE /conversations/<id>/bots/<bot_id>` - Remove bot from conversation (returns bot list)

### Key Features

**Instant Message Updates**: User messages appear immediately via Hyperscript, while the bot response is appended when received using `hx-swap="beforeend"`.

**Typing Animation**: A "thinking..." animation appears letter-by-letter while waiting for bot responses, looping continuously until the response arrives.

**Modal Management**: All modals (Add Bot, Create Bot, New Conversation) are managed with Hyperscript for declarative show/hide logic.

**Smart Routing**: The hidden RouterBot analyzes every message and automatically selects the most appropriate specialist bot to respond.
