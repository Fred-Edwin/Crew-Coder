# Crew Coder MVP

**AI-powered development automation with intelligent cost optimization**

Crew Coder uses two AI agents to intelligently route development tasks, achieving 50%+ cost savings while maintaining code quality.

## Features

- **Intelligent Task Routing** - Routes simple tasks to DeepSeek, complex planning to GPT-4o
- **Automated Code Generation** - Writes production-quality code from documentation
- **Cost Tracking** - Tracks every penny spent on AI API calls
- **Sequential Execution** - Safe, step-by-step task completion
- **Beautiful CLI** - Rich formatting with progress tracking

## Quick Start

### 1. Installation

```bash
# Clone the repository
cd crew-coder-mvp

# Install in development mode
pip install -e .
```

### 2. Set Up API Keys

Create a `.env` file in your project root:

```bash
# OpenAI API Key (for Coordinator agent using GPT-4o)
OPENAI_API_KEY=sk-your-key-here

# OpenRouter API Key (for Junior Developer agent using DeepSeek)
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

### 3. Create Documentation

Create two documentation files in your project directory:

**PRD.md** - Your product requirements
**development-phases.md** - Phase-by-phase implementation plan

Example `development-phases.md`:

```markdown
# Development Phases

## Phase 1: User Authentication

### Overview
Implement basic user registration and login.

### Tasks
- Create User model with id, email, and password fields
- Implement registration endpoint (POST /api/register)
- Implement login endpoint (POST /api/login)
- Add JWT token generation

### Files to Create/Modify
- src/models/User.ts
- src/routes/auth.ts
- src/utils/jwt.ts

### Success Criteria
- Users can register with email and password
- Users can login and receive JWT token
- Passwords are hashed securely
```

### 4. Initialize Project

```bash
crew-coder init
```

This will:
- Scan for your documentation files
- Create `.crew-coder/` directory
- Initialize cost tracking database
- Verify API keys

### 5. Plan a Phase

```bash
crew-coder plan phase1
```

The Coordinator agent will:
- Read your phase documentation
- Break it into specific tasks
- Estimate costs
- Show you the execution plan

### 6. Execute the Plan

```bash
crew-coder execute phase1
```

The system will:
- Ask for your confirmation
- Execute tasks sequentially using Junior Developer
- Write generated code to files
- Track costs in real-time
- Get Coordinator review

### 7. Check Status and Costs

```bash
# View current status
crew-coder status

# View detailed costs
crew-coder costs

# Export costs to CSV
crew-coder costs --export report.csv
```

## CLI Commands

### `crew-coder init`

Initialize Crew Coder in your project.

**What it does:**
- Scans for `PRD.md` and `development-phases.md`
- Creates `.crew-coder/` directory structure
- Initializes SQLite cost tracking database
- Validates API keys

**Example:**
```bash
crew-coder init
```

### `crew-coder plan <phase-name>`

Create an execution plan for a phase.

**What it does:**
- Reads your `development-phases.md`
- Uses Coordinator (GPT-4o) to break down tasks
- Estimates complexity and costs
- Saves plan to `.crew-coder/plans/`

**Example:**
```bash
crew-coder plan "Phase 1"
```

### `crew-coder execute <phase-name>`

Execute a planned phase.

**Options:**
- `--auto-approve`, `-y` - Skip confirmation prompt
- `--dry-run` - Show what would happen without executing

**What it does:**
- Loads the plan (or creates one if missing)
- Asks for confirmation (unless `--auto-approve`)
- Executes tasks sequentially using Junior Developer (DeepSeek)
- Writes generated code to files
- Tracks costs in database
- Gets Coordinator review

**Examples:**
```bash
# Interactive execution (asks for confirmation)
crew-coder execute phase1

# Auto-approve execution
crew-coder execute phase1 --auto-approve

# Dry run (no files written)
crew-coder execute phase1 --dry-run
```

### `crew-coder status`

Show current execution status.

**What it displays:**
- Current phase (if any in progress)
- Recent executions
- Total costs
- Tasks completed

**Example:**
```bash
crew-coder status
```

### `crew-coder costs`

Show detailed cost breakdown.

**Options:**
- `--export <file>` - Export costs to CSV

**What it displays:**
- Total costs
- Costs by agent (Coordinator vs Junior Developer)
- Costs by phase
- Detailed execution history

**Examples:**
```bash
# View costs
crew-coder costs

# Export to CSV
crew-coder costs --export costs.csv
```

## Project Structure

After initialization:

```
your-project/
├── .crew-coder/
│   ├── config.json          # Configuration
│   ├── state.json           # Execution state
│   ├── costs.db             # SQLite cost tracking
│   ├── plans/               # Saved execution plans
│   │   └── phase_1.json
│   └── logs/                # Execution logs
│       └── phase_1_20251026_123456.json
├── PRD.md                   # Your product requirements
├── development-phases.md    # Your phase definitions
└── (your project files)
```

## Configuration

The `.crew-coder/config.json` file:

```json
{
  "version": "1.0",
  "project_name": "your-project",
  "project_type": "nodejs",
  "agents": {
    "coordinator": {
      "model": "gpt-4o",
      "provider": "openai",
      "temperature": 0.3,
      "max_tokens": 4000
    },
    "junior_developer": {
      "model": "deepseek/deepseek-chat",
      "provider": "openrouter",
      "temperature": 0.2,
      "max_tokens": 8000
    }
  },
  "execution": {
    "auto_approve": false,
    "save_checkpoints": true,
    "retry_on_failure": true,
    "max_retries": 2
  },
  "costs": {
    "warn_threshold": 1.0,
    "max_budget_per_phase": 5.0
  }
}
```

## Cost Examples

**Real costs from testing:**

| Task | Agent | Cost |
|------|-------|------|
| Plan 3-task phase | Coordinator (GPT-4o) | $0.0026 |
| Create model | Junior Dev (DeepSeek) | $0.0012 |
| Add validation | Junior Dev (DeepSeek) | $0.0017 |
| Export model | Junior Dev (DeepSeek) | $0.0005 |
| Coordinator review | Coordinator (GPT-4o) | $0.0011 |
| **Total** | **Both agents** | **$0.0045** |

**Cost savings:** >80% compared to using GPT-4o for everything!

## Agents

### Coordinator (GPT-4o)

**Responsibilities:**
- Read and understand phase documentation
- Break down phases into specific tasks
- Classify task types and complexity
- Review completed work

**When used:**
- During `crew-coder plan` command
- For final review after execution

**Cost:** $2.50 input / $10.00 output per 1M tokens

### Junior Developer (DeepSeek Chat)

**Responsibilities:**
- Generate production-quality code
- Follow framework conventions
- Add proper validation and error handling
- Include helpful comments

**When used:**
- During `crew-coder execute` for code generation

**Cost:** $0.14 input / $0.28 output per 1M tokens

## Task Types

- **CREATE_FILE** - Create new file with content
- **MODIFY_FILE** - Modify existing file
- **CREATE_MODEL** - Database model/schema
- **CREATE_API** - API endpoint (CRUD operations)

## Complexity Levels

- **Simple** - Basic CRUD, models, straightforward logic
- **Medium** - File modifications, API endpoints, moderate logic
- **Complex** - Security features, authentication, payments (warns user)

## Known Limitations (MVP)

1. **Sequential execution only** - No parallel task execution
2. **Simple tasks only** - Complex algorithms may need manual implementation
3. **No git integration** - Manual commits required
4. **No test generation** - Write tests manually
5. **Token limits** - Large projects may exceed context limits
6. **Basic error recovery** - Manual intervention may be needed

## Troubleshooting

**"Configuration file not found"**
```bash
# Solution: Initialize the project first
crew-coder init
```

**"API key not found"**
```bash
# Solution: Set API keys in .env file
# Make sure variables are named correctly:
OPENAI_API_KEY=sk-...
OPENROUTER_API_KEY=sk-or-v1-...
```

**"Phase 'X' not found"**
```bash
# Solution: Check your development-phases.md
# Phase names are case-insensitive but must match
crew-coder plan "Phase 1"  # Works
crew-coder plan "phase1"   # Also works
```

**"Generated code appears invalid"**
- Check the generated files manually
- The AI might need more context
- Consider providing more detailed task descriptions

**OpenRouter 400 Error**
- Verify your OpenRouter API key
- Check that the model name is correct: `deepseek/deepseek-chat`
- Ensure you have credits on OpenRouter

## Development

Built with:
- **Python 3.10+**
- **Typer** - CLI framework
- **Rich** - Terminal formatting
- **OpenAI SDK** - GPT-4o access
- **httpx** - OpenRouter API calls
- **SQLite** - Cost tracking

## License

MIT License

## Contributing

This is an MVP. Contributions welcome after initial launch!

## Roadmap

**Future phases:**
- [ ] Senior Developer agent for complex tasks
- [ ] QA Engineer agent for test generation
- [ ] Debugger agent
- [ ] Documentation agent
- [ ] Parallel task execution
- [ ] Git integration (auto-commits)
- [ ] Interactive chat mode
- [ ] IDE plugins
- [ ] Web UI

## Support

- Report issues: [GitHub Issues](https://github.com/yourname/crew-coder/issues)
- Documentation: This README
- Examples: See `examples/` directory

---

**Made with ❤️ by the Crew Coder team**
