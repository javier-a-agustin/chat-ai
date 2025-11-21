# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Docker (Primary Development Method)

```bash
# Start application (includes Flask + Ollama containers)
docker-compose up --build

# Stop application
docker-compose down

# View logs
docker-compose logs web
docker-compose logs ollama

# Check running services
docker-compose ps
```

### Ollama Model Management

```bash
# Pull a model (required on first run)
docker-compose exec ollama ollama pull tinyllama

# List available models
docker-compose exec ollama ollama list

# Pull other lightweight models
docker-compose exec ollama ollama pull phi
docker-compose exec ollama ollama pull llama2
```

### Local Development (Without Docker)

```bash
# Install dependencies
pip install -r requirements.txt

# Run Flask app locally
python run.py

# Note: Requires separate Ollama instance and OLLAMA_HOST env var
```

### Code Quality

```bash
# Format code with Black
black .

# Check formatting without changes
black --check .

# Run linter
flake8

# Run both format and lint
make format
make lint
make check
```

### Database Operations

```bash
# Database is auto-initialized on first run via init_db() in database.py
# SQLite file location: chatroom.db (in container) or instance/chatroom.db (local)

# Reset database (stop containers and rebuild)
docker-compose down
docker-compose up --build
```

## Architecture Overview

### Core Pattern: RouterBot Intelligence

The application uses a **hidden RouterBot** that intelligently routes user messages to specialized bots:

1. User sends message → saved to database
2. `RouterService.route_message()` invokes RouterBot
3. RouterBot analyzes message content and available bots
4. Returns most appropriate specialist bot
5. Selected bot generates response via `OllamaService`
6. Bot response saved and displayed

**Key insight**: RouterBot is marked `is_router=True` in database and excluded from UI, making it invisible to users while providing intelligent routing.

### Service Layer Architecture

**OllamaService** (`app/services/ollama_service.py`)
- Handles all Ollama API communication
- Constructs prompts with system context
- Error handling for connection issues
- Model management (check, pull)

**RouterService** (`app/services/router_service.py`)
- Depends on OllamaService
- Implements routing logic
- Parses RouterBot responses to extract bot names
- Fallback to first available bot if routing fails

### Database Relationships

**Many-to-Many**: Conversations ↔ Bots
- Junction table: `conversation_bots`
- Allows multiple bots per conversation
- Same bot can participate in multiple conversations

**One-to-Many**: Conversation → Messages
- Cascade delete: deleting conversation removes all messages
- Messages store both user and bot responses

**Optional Foreign Key**: Message → Bot
- `bot_id` is NULL for user messages
- Non-NULL for bot responses (links to which bot responded)

### Frontend Stack: HTMX + Hyperscript + Tailwind CSS

The frontend uses a modern, low-JavaScript approach:

**HTMX** - Reactive updates without full page reloads
- Form submissions use `hx-post` to send data and swap content
- `hx-target` specifies which DOM element to update
- `hx-swap` controls how content is replaced (innerHTML, outerHTML, etc.)
- Server detects HTMX requests via `HX-Request` header

**Hyperscript** - Event handling and DOM manipulation
- Alternative to vanilla JavaScript for common UI interactions
- Inline declarative syntax: `_="on click toggle .hidden on #modal"`
- Used for modal show/hide, class toggles, animations
- Documentation: https://hyperscript.org/

**Tailwind CSS** - Utility-first styling
- CDN version loaded in base.html
- Responsive design with utility classes
- Custom color configuration for primary/secondary

**Partials** (`templates/partials/`)
- `conversation_view.html` - Full conversation (messages + form with correct action)
- `messages.html` - Message list container (loops through messages)
- `message.html` - Individual message component (bot or user)
- `bot_list.html` - Bot management list
- `conversation_list.html` - Conversation sidebar list
- `add_bot_modal.html` - Add bot to conversation modal
- `create_bot_modal.html` - Create custom bot modal
- `new_conversation_modal.html` - New conversation modal

**Key Routes** (`app/routes.py`)
- All routes are HTMX-first and return HTML partials
- Form data accessed via `request.form` (HTMX sends as form data)
- No JSON endpoints - pure hypermedia-driven architecture

**Conversation Switching Flow**:
1. User clicks conversation button → `hx-get="/conversations/{id}/view"`
2. Server renders `conversation_view.html` with messages + form (correct `hx-post` action)
3. HTMX swaps entire view (messages + form) into `#conversation-view-container`
4. Form action is always correct because it's server-rendered with conversation ID
5. Hyperscript updates styling and loads bots list

**Message Sending Flow** (Optimistic UI):
1. User submits message → Hyperscript immediately appends user message to UI
2. "Thinking..." animation starts (letter-by-letter typing, loops continuously)
3. Backend saves user message, invokes RouterBot, generates bot response
4. Backend returns only the bot message as HTML partial
5. HTMX appends bot message with `hx-swap="beforeend"`
6. Thinking animation stops and is hidden
7. Auto-scroll to bottom of messages

### Database Initialization & Seeding

**Automatic on app creation** (`app/__init__.py`):
- `init_db(app)` called in `create_app()`
- Creates all tables via `db.create_all()`
- Seeds default bots if database is empty

**Default Bots** (`app/database.py`):
- RouterBot (hidden, `is_router=True`)
- EmailBot, CodeBot, AccountingBot, JokeBot
- Default "General Chat" conversation created
- All non-router bots added to default conversation

**Important**: Seeding is idempotent - checks if bots exist before creating.

## Key Implementation Details

### Environment Variables

The app reads from environment (set in docker-compose.yml):
- `OLLAMA_HOST` - Ollama API endpoint (default: `http://ollama:11434`)
- `OLLAMA_MODEL` - Default model (default: `tinyllama`)
- `FLASK_ENV` - Set to `development` for auto-reload

### Flask App Factory Pattern

Uses factory pattern (`create_app()`) rather than global app instance:
- Enables easier testing and multiple configurations
- Database initialization happens within app context
- Blueprint registration (`routes.bp`) separates concerns

### Model Serialization

All models have `to_dict()` methods for JSON serialization:
- Kept for potential future API needs or debugging
- **Not used** in current HTMX-only implementation (all routes render HTML)

### Bot Creation Validation

When creating custom bots (`POST /bots`):
- Name must be unique (enforced by database constraint)
- System prompt is required (defines bot behavior)
- Model defaults to `tinyllama` if not specified
- New bots are **not** auto-added to conversations (user must manually add)

### Message Flow & State Management

State is server-side (SQLite), not client-side:
- No Redux, Vuex, or client state management
- HTMX fetches server-rendered HTML on every interaction
- Current conversation ID stored in `window.currentConversationId` JavaScript variable
- Hyperscript uses this variable when adding bots to conversations
- Optimistic UI: User messages rendered client-side immediately, bot responses come from server

### Ollama Integration Specifics

**Prompt Construction**:
```python
full_prompt = f"{system_prompt}\n\nUser: {prompt}\n\nAssistant:"
```

**Stream vs Non-Stream**:
- Uses `"stream": False` for simpler response handling
- Could be changed to `True` for streaming responses (requires different parsing)

**Timeout**: 30 seconds for generation, 300 seconds for model pull

## Frontend Enhancement Tips

### Using Hyperscript for Modals

Instead of JavaScript functions, you can use Hyperscript inline:

```html
<!-- Open modal -->
<button _="on click remove .hidden from #modal">Open Modal</button>

<!-- Close modal -->
<button _="on click add .hidden to #modal">Close Modal</button>

<!-- Toggle modal -->
<button _="on click toggle .hidden on #modal">Toggle Modal</button>
```

### HTMX Events and Hyperscript

Combine HTMX events with Hyperscript:

```html
<!-- Auto-scroll after HTMX swap -->
<div hx-post="/api/messages"
     _="on htmx:afterSwap
        call element.scrollIntoView({behavior: 'smooth'})">
</div>

<!-- Show loading spinner during request -->
<form hx-post="/api/submit"
      _="on htmx:beforeRequest add .loading
         on htmx:afterRequest remove .loading">
</form>
```

### Progressive Enhancement Pattern

The app follows progressive enhancement:
1. **Base**: Form works with standard HTTP POST (no JavaScript)
2. **Enhanced**: HTMX intercepts and makes AJAX request
3. **Polished**: Hyperscript adds animations and UX improvements

## Common Gotchas

1. **Ollama must be running before bots can respond** - Pull model first!
2. **RouterBot is hidden** - Don't filter by `is_router=False` when querying all bots for admin purposes
3. **Volume mounting** - Changes to Python files auto-reload in Docker due to volume mount
4. **Database persistence** - SQLite file persists between container restarts but is lost on `docker-compose down -v`
5. **Hyperscript syntax** - Uses underscore `_` attribute, not `data-script` or custom attributes
6. **CDN versions** - HTMX, Hyperscript, and Tailwind all loaded via CDN (no build step required)
7. **Modal organization** - All modals are now in separate partial files in `templates/partials/` for better modularity
8. **Optimistic UI** - User messages are instantly shown via Hyperscript before server confirmation
9. **Thinking animation** - Uses JavaScript `setInterval` for smooth letter-by-letter typing effect
10. **Pure HTMX** - No JSON endpoints, all responses are HTML partials (hypermedia-driven architecture)
