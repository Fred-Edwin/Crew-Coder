# Product Requirements Document: Crew Coder MVP
# Two-Agent Prototype

**Version:** 1.0 MVP  
**Date:** October 26, 2025  
**Status:** Implementation Ready  
**Owner:** Engineering Team

---

## 1. Executive Summary

**Crew Coder MVP** is a simplified CLI tool that uses two AI agents to automate basic software development tasks. This MVP focuses on proving the core concept: intelligent task routing between a planning agent (Coordinator) and an execution agent (Junior Developer) to reduce costs while maintaining code quality.

### MVP Scope
- **2 agents only**: Coordinator + Junior Developer
- **Sequential execution**: No parallel processing
- **Simple tasks**: CRUD operations, models, basic features
- **Manual approval**: Human review before execution
- **Basic cost tracking**: Simple token counting

### Success Criteria
- Successfully plan and execute 3 complete phases across 2 test projects
- Achieve 50%+ cost savings vs using premium model alone
- Complete execution without crashes
- Clear error messages when things fail
- Total development time: 4-6 weeks

---

## 2. Core Features (MVP Only)

### 2.1 Two-Agent System

| Agent | Model | Cost/1M tokens | Responsibilities |
|-------|-------|----------------|------------------|
| **Coordinator** | GPT-4o | $2.50 / $10.00 | Read docs, break down phases into tasks, validate results |
| **Junior Developer** | DeepSeek Coder v3 | $0.14 / $0.28 | Write code, create files, make changes |

**What We're Skipping (for now):**
- ❌ Multiple developers (Senior/Junior split)
- ❌ QA Engineer agent
- ❌ Debugger agent
- ❌ Documentation agent
- ❌ Complex routing logic

**Agent Capabilities (Both):**
- Read files from project
- Write/modify files
- Execute basic shell commands (ls, cat, etc.)
- Access project documentation

### 2.2 Simple Task Routing

**No complex scoring algorithm yet.** Instead:

```
All tasks go to Junior Developer EXCEPT:
- Initial planning (Coordinator)
- Final review (Coordinator)
- If task description contains keywords: "security", "auth", "payment", "crypto"
  → Show warning: "This task may be complex. Consider manual implementation."
```

**Task Types (MVP):**
1. **CREATE_FILE** - Create new file with content
2. **MODIFY_FILE** - Change existing file
3. **CREATE_MODEL** - Database model/schema
4. **CREATE_API** - API endpoint (basic CRUD)

### 2.3 CLI Interface (Simplified)

**MVP Commands:**

```bash
# 1. Initialize project
crew-coder init

# 2. Plan a phase (shows plan, doesn't execute)
crew-coder plan <phase-name>

# 3. Execute a phase (requires approval after planning)
crew-coder execute <phase-name>

# 4. Show what was done
crew-coder status

# 5. Show costs
crew-coder costs
```

**That's it. Five commands.**

---

## 3. Detailed Command Specs

### 3.1 `crew-coder init`

**What it does:**
1. Looks for documentation files in current directory:
   - `PRD.md` (required)
   - `development-phases.md` (required)
   - `design.md` (optional)
2. Creates `.crew-coder/` directory with:
   - `config.json` - Basic configuration
   - `costs.db` - SQLite database for cost tracking
   - `state.json` - Current execution state
3. Detects project type (Node.js, Python, or "other")
4. Prints success message with next steps

**Error cases:**
- No documentation files found → Print helpful error with example
- Already initialized → Ask if user wants to re-initialize
- No write permissions → Clear error message

**Example output:**
```
✅ Crew Coder initialized!

Found documentation:
  📄 PRD.md
  📋 development-phases.md

Project type: Node.js (detected package.json)

Configuration saved to .crew-coder/

Next steps:
  1. Review your development-phases.md
  2. Run: crew-coder plan phase1
```

### 3.2 `crew-coder plan <phase-name>`

**What it does:**
1. Read `development-phases.md`
2. Find the section matching `<phase-name>`
3. Send to Coordinator agent with prompt:
   ```
   Read this phase description and break it into specific tasks.
   For each task, specify:
   - Task description (what to do)
   - Task type (CREATE_FILE, MODIFY_FILE, CREATE_MODEL, CREATE_API)
   - Files involved
   - Estimated complexity (simple/medium/complex)
   
   Return as JSON array.
   ```
4. Parse Coordinator's response
5. Display plan in readable format
6. Save plan to `.crew-coder/plans/<phase-name>.json`
7. Show estimated cost
8. **DO NOT EXECUTE** - just plan

**Example output:**
```
📋 Planning Phase 1: User Authentication

Coordinator is reading your documentation...
⏱️  Cost so far: $0.0045

Plan created with 5 tasks:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Task 1: Create User model
  Type: CREATE_MODEL
  Files: src/models/User.ts
  Agent: Junior Developer
  Complexity: Simple
  Estimated cost: $0.002

Task 2: Create user registration endpoint  
  Type: CREATE_API
  Files: src/routes/auth.ts
  Agent: Junior Developer
  Complexity: Simple
  Estimated cost: $0.003

[... more tasks ...]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total estimated cost: $0.0127
Total tasks: 5

Plan saved to: .crew-coder/plans/phase1.json

To execute: crew-coder execute phase1
```

**Error cases:**
- Phase not found in documentation → List available phases
- Coordinator returns invalid JSON → Retry once, then show error
- Coordinator refuses (too vague) → Show Coordinator's explanation

### 3.3 `crew-coder execute <phase-name>`

**What it does:**
1. Load plan from `.crew-coder/plans/<phase-name>.json`
2. If no plan exists → Run `crew-coder plan <phase-name>` first
3. Show plan summary
4. **Ask for confirmation**: "Execute these 5 tasks? [y/N]"
5. For each task (sequentially):
   a. Show task details
   b. Send task to Junior Developer with file context
   c. Capture Junior Developer's response
   d. Write files to disk
   e. Track tokens and cost
   f. Show progress
6. After all tasks complete:
   a. Ask Coordinator to review changes
   b. Show final summary
   c. Save execution log

**Example output:**
```
📋 Loaded plan: Phase 1 (5 tasks)

Estimated cost: $0.0127
Estimated time: 2-3 minutes

Execute? [y/N]: y

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚙️  Task 1/5: Create User model

Agent: Junior Developer
Files: src/models/User.ts

Executing... ⏳

✅ Completed in 8.2s
   📝 Created: src/models/User.ts (47 lines)
   💰 Cost: $0.0019
   📊 Running total: $0.0019

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚙️  Task 2/5: Create registration endpoint

[... continues ...]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✅ Phase 1 Complete!

Tasks completed: 5/5
Files created: 3
Files modified: 2
Total cost: $0.0134
Total time: 43s

Coordinator review: All tasks completed successfully. 
Code follows conventions. Ready for testing.

💾 Execution log saved to: .crew-coder/logs/phase1-2025-10-26.json
```

**Error cases:**
- File already exists → Ask to overwrite or skip
- Junior Developer fails → Show error, ask to retry or skip
- No write permissions → Clear error
- Ctrl+C pressed → Save progress, allow resume

**Safety features:**
- **Dry-run mode**: Add `--dry-run` flag to see what would happen
- **Auto-approve**: Add `--auto-approve` to skip confirmation
- **Checkpoint saves**: Save after each task in case of crash

### 3.4 `crew-coder status`

**What it does:**
1. Read `.crew-coder/state.json`
2. Show current execution state
3. Show recent activity
4. Show cost summary

**Example output:**
```
📊 Crew Coder Status

Current Phase: phase1
Status: In Progress (Task 3/5)
Last activity: 2 minutes ago

Recent executions:
  ✅ phase1 - In Progress - $0.0067 spent
  ⏸️  phase2 - Not started

Total cost (all time): $0.0112
Total files created: 8
Total files modified: 3

Last 3 tasks:
  ✅ Create User model (43s ago) - $0.0019
  ✅ Create registration endpoint (1m ago) - $0.0024
  🔄 Create login endpoint (in progress...)
```

### 3.5 `crew-coder costs`

**What it does:**
1. Read from `costs.db`
2. Show cost breakdown

**Example output:**
```
💰 Cost Breakdown

Total spent: $0.0134

By Agent:
  Coordinator:      $0.0045  (33%)
  Junior Developer: $0.0089  (67%)

By Phase:
  phase1: $0.0134 (5 tasks, 43s)

By Task Type:
  CREATE_MODEL: $0.0019
  CREATE_API:   $0.0098
  MODIFY_FILE:  $0.0017

Recent activity (last 7 days):
  Oct 26: $0.0134
  Total:  $0.0134

Export: crew-coder costs --export costs.csv
```

---

## 4. Required Documentation Format

### 4.1 development-phases.md

Users must create this file. Here's the required format:

```markdown
# Development Phases

## Phase 1: User Authentication

### Overview
Implement basic user registration and login with JWT tokens.

### Tasks
- Create User model with email and hashed password
- Implement user registration endpoint (POST /api/register)
- Implement user login endpoint (POST /api/login)
- Create JWT token generation utility
- Create authentication middleware

### Files to Create/Modify
- src/models/User.ts
- src/routes/auth.ts
- src/utils/jwt.ts
- src/middleware/auth.ts

### Success Criteria
- Users can register with email and password
- Users can login and receive JWT token
- Passwords are hashed with bcrypt

## Phase 2: Basic Profile Management

[... next phase ...]
```

**What makes good documentation:**
- Clear task descriptions (specific, not vague)
- Explicit file paths
- Realistic scope (5-10 tasks per phase max)
- Simple features (CRUD, models, basic APIs)

**What to avoid:**
- Vague descriptions like "make it work"
- Security-critical features (payment processing, OAuth)
- Complex algorithms
- More than 10 tasks per phase

---

## 5. Technical Architecture

### 5.1 Project Structure

```
crew-coder/
├── src/
│   ├── __init__.py
│   ├── main.py                 # CLI entry point (Typer)
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py             # Base Agent class
│   │   ├── coordinator.py      # Coordinator agent
│   │   └── junior_dev.py       # Junior Developer agent
│   ├── core/
│   │   ├── __init__.py
│   │   ├── planner.py          # Phase planning logic
│   │   ├── executor.py         # Task execution logic
│   │   └── file_handler.py     # File read/write operations
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py             # Task data model
│   │   ├── plan.py             # Plan data model
│   │   └── execution.py        # Execution state model
│   ├── tracking/
│   │   ├── __init__.py
│   │   ├── cost_tracker.py     # Cost tracking with SQLite
│   │   └── logger.py           # Execution logging
│   └── utils/
│       ├── __init__.py
│       ├── llm.py              # LLM API calls (OpenRouter)
│       ├── config.py           # Configuration management
│       └── display.py          # Rich console output
├── tests/
│   ├── test_agents.py
│   ├── test_planner.py
│   ├── test_executor.py
│   └── fixtures/               # Test project examples
├── examples/
│   └── simple-api/
│       ├── PRD.md
│       └── development-phases.md
├── pyproject.toml
├── README.md
└── .gitignore
```

### 5.2 Core Data Models

```python
# Task model
@dataclass
class Task:
    id: str
    description: str
    type: TaskType  # CREATE_FILE, MODIFY_FILE, etc.
    files: List[str]
    complexity: str  # "simple", "medium", "complex"
    agent: str  # "Coordinator" or "Junior Developer"
    status: TaskStatus  # PENDING, IN_PROGRESS, COMPLETED, FAILED
    
    # Execution details (populated after execution)
    output: Optional[str] = None
    cost: float = 0.0
    execution_time: float = 0.0
    tokens_used: Dict[str, int] = None

# Plan model
@dataclass
class Plan:
    phase_name: str
    tasks: List[Task]
    estimated_cost: float
    created_at: datetime
    executed: bool = False

# Execution state
@dataclass
class ExecutionState:
    current_phase: Optional[str]
    current_task_index: int
    total_cost: float
    tasks_completed: int
    last_activity: datetime
```

### 5.3 Key Components

**1. LLM Interface (utils/llm.py)**
```python
def call_llm(
    model: str,  # "gpt-4o" or "deepseek/deepseek-coder-v3"
    messages: List[Dict[str, str]],
    system_prompt: Optional[str] = None,
    provider: str = "openai"  # "openai" or "openrouter"
) -> Tuple[str, int, int, float]:
    """
    Call LLM via OpenAI or OpenRouter
    
    Args:
        model: Model identifier
        messages: Chat messages
        system_prompt: Optional system prompt
        provider: "openai" for OpenAI API, "openrouter" for OpenRouter
    
    Returns:
        (response_text, input_tokens, output_tokens, cost)
    """
    # Route to appropriate API based on provider
    # Track tokens
    # Calculate cost
    # Return results
```

**2. Coordinator Agent (agents/coordinator.py)**
```python
class Coordinator:
    def plan_phase(self, phase_doc: str) -> List[Task]:
        """
        Read phase documentation and create task list
        """
        prompt = f"""
        Read this phase description and create a detailed task list.
        
        {phase_doc}
        
        Return JSON array of tasks with format:
        [
          {{
            "description": "Create User model",
            "type": "CREATE_MODEL",
            "files": ["src/models/User.ts"],
            "complexity": "simple"
          }},
          ...
        ]
        """
        
        response, tokens_in, tokens_out, cost = call_llm(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            provider="openai"
        )
        
        # Parse JSON response
        # Create Task objects
        # Return list
    
    def review_execution(self, tasks: List[Task]) -> str:
        """
        Review completed tasks and provide feedback
        """
        # Build summary of what was done
        # Ask Coordinator for review
        # Return review text
```

**3. Junior Developer Agent (agents/junior_dev.py)**
```python
class JuniorDeveloper:
    def execute_task(self, task: Task, context: Dict) -> str:
        """
        Execute a single task
        
        Args:
            task: Task to execute
            context: Relevant project files and documentation
        
        Returns:
            Generated code/content
        """
        # Build prompt with task details and context
        # Call LLM via OpenRouter
        response, tokens_in, tokens_out, cost = call_llm(
            model="deepseek/deepseek-coder-v3",
            messages=[{"role": "user", "content": prompt}],
            provider="openrouter"
        )
        # Return generated code
```

**4. Planner (core/planner.py)**
```python
def plan_phase(phase_name: str, docs_path: str) -> Plan:
    """
    Create execution plan for a phase
    """
    # Read development-phases.md
    # Extract phase section
    # Send to Coordinator
    # Parse tasks
    # Estimate costs
    # Save plan
    # Return Plan object
```

**5. Executor (core/executor.py)**
```python
def execute_plan(plan: Plan, auto_approve: bool = False) -> ExecutionResult:
    """
    Execute all tasks in a plan sequentially
    """
    # Load plan
    # Ask for confirmation (unless auto_approve)
    # For each task:
    #   - Show progress
    #   - Execute task
    #   - Save files
    #   - Track cost
    #   - Handle errors
    # Coordinator review
    # Save execution log
```

### 5.4 Technology Stack

**Core:**
- Python 3.10+
- Typer (CLI framework)
- Rich (terminal UI)
- OpenAI SDK (for Coordinator agent)
- OpenRouter SDK (for Junior Developer agent)

**Storage:**
- SQLite (cost tracking)
- JSON files (plans, state, logs)

**Testing:**
- pytest
- pytest-mock
- Test fixtures with sample projects

**No heavy frameworks:**
- ❌ No CrewAI (too complex for MVP)
- ❌ No LangChain (too much overhead)
- ❌ No complex orchestration
- ✅ Simple, direct API calls

---

## 6. Error Handling Strategy

### 6.1 Expected Failures

**LLM failures:**
- Rate limiting → Wait and retry (exponential backoff)
- Invalid JSON response → Retry once with clearer instructions
- Timeout → Show error, allow manual retry

**File operations:**
- File exists → Ask user to overwrite/skip/rename
- No write permissions → Clear error with fix suggestion
- Invalid path → Show error, suggest correction

**User errors:**
- Missing documentation → Show example and helpful error
- Phase not found → List available phases
- Invalid command → Show help text

### 6.2 Error Message Examples

**Good error messages:**
```
❌ Error: Phase 'phase3' not found

Available phases in development-phases.md:
  • phase1: User Authentication
  • phase2: Profile Management

Did you mean 'phase2'?
```

**Bad error messages:**
```
Error: KeyError 'phase3'  ← Too technical, not helpful
```

### 6.3 Recovery Strategy

- **Save progress frequently**: After each task completion
- **Allow resume**: If execution stops, can continue from last completed task
- **Rollback option**: Can revert last phase execution (future feature)

---

## 7. Cost Tracking Implementation

### 7.1 Database Schema (SQLite)

```sql
-- costs.db

CREATE TABLE executions (
    id TEXT PRIMARY KEY,
    phase_name TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    status TEXT,  -- 'completed', 'failed', 'in_progress'
    total_cost REAL
);

CREATE TABLE tasks (
    id TEXT PRIMARY KEY,
    execution_id TEXT,
    task_description TEXT,
    agent TEXT,
    model TEXT,
    input_tokens INTEGER,
    output_tokens INTEGER,
    cost REAL,
    execution_time REAL,
    status TEXT,
    created_at TIMESTAMP,
    FOREIGN KEY (execution_id) REFERENCES executions(id)
);

CREATE TABLE api_calls (
    id TEXT PRIMARY KEY,
    task_id TEXT,
    model TEXT,
    input_tokens INTEGER,
    output_tokens INTEGER,
    cost REAL,
    timestamp TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id)
);
```

### 7.2 Cost Calculation

```python
# Model pricing (per 1M tokens)
PRICING = {
    "gpt-4o": {
        "input": 2.50,
        "output": 10.00
    },
    "deepseek/deepseek-coder-v3": {
        "input": 0.14,
        "output": 0.28
    }
}

def calculate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Calculate cost in dollars"""
    pricing = PRICING[model]
    input_cost = (input_tokens / 1_000_000) * pricing["input"]
    output_cost = (output_tokens / 1_000_000) * pricing["output"]
    return input_cost + output_cost
```

---

## 8. Configuration File Format

### 8.1 .crew-coder/config.json

```json
{
  "version": "1.0",
  "project_name": "my-app",
  "project_type": "nodejs",
  "agents": {
    "coordinator": {
      "model": "gpt-4o",
      "provider": "openai",
      "temperature": 0.3,
      "max_tokens": 4000
    },
    "junior_developer": {
      "model": "deepseek/deepseek-coder-v3",
      "provider": "openrouter",
      "temperature": 0.2,
      "max_tokens": 8000
    }
  },
  "api_keys": {
    "openai_key_env": "OPENAI_API_KEY",
    "openrouter_key_env": "OPENROUTER_API_KEY"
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

---

## 9. Testing Strategy (MVP)

### 9.1 Test Pyramid

**Unit Tests (60%):**
- Task parsing
- Cost calculation
- File operations
- JSON validation

**Integration Tests (30%):**
- Full planning flow
- Single task execution
- Database operations

**End-to-End Tests (10%):**
- Complete phase execution (1 simple test project)

### 9.2 Test Projects

Create 2 minimal test projects:

**Project 1: Simple API (Node.js + Express)**
- Phase 1: Create basic User model and CRUD endpoints
- 3 tasks total
- Expected cost: ~$0.02

**Project 2: Python Flask API**
- Phase 1: Create Todo model and REST API
- 4 tasks total
- Expected cost: ~$0.03

### 9.3 Success Criteria

- All 2 test projects execute without crashes
- Costs are accurately tracked (±10%)
- Files are created correctly
- Error messages are helpful
- Can recover from common failures

---

## 10. Documentation (MVP)

### 10.1 User Documentation

**README.md** (essential):
- Installation instructions
- Quick start (5-minute guide)
- Command reference
- Example project
- Troubleshooting

**EXAMPLES.md**:
- Sample development-phases.md
- Sample PRD.md
- Two complete example projects

### 10.2 What We're NOT Documenting Yet

- ❌ API reference (no public API yet)
- ❌ Plugin development
- ❌ Advanced configuration
- ❌ Architecture deep-dive

Keep it simple. Users need to:
1. Install
2. Create docs
3. Run commands
4. Get results

---

## 11. Development Timeline

### Week 1-2: Foundation
- [ ] Project setup
- [ ] CLI skeleton (Typer + Rich)
- [ ] Basic file operations
- [ ] OpenRouter integration
- [ ] Cost tracking database
- [ ] Configuration management

**Deliverable**: Can run `crew-coder init` successfully

### Week 3: Planning System
- [ ] Coordinator agent implementation
- [ ] Documentation parsing
- [ ] Task extraction from LLM responses
- [ ] Plan generation
- [ ] `crew-coder plan` command working

**Deliverable**: Can generate valid plans from documentation

### Week 4: Execution System
- [ ] Junior Developer agent implementation
- [ ] Task executor
- [ ] File writing
- [ ] Progress display
- [ ] `crew-coder execute` command working

**Deliverable**: Can execute simple phase end-to-end

### Week 5: Polish & Testing
- [ ] Error handling
- [ ] Cost tracking accuracy
- [ ] `status` and `costs` commands
- [ ] Test with 2 example projects
- [ ] Bug fixes

**Deliverable**: MVP is stable and usable

### Week 6: Documentation & Launch Prep
- [ ] README with examples
- [ ] Example projects
- [ ] Video demo
- [ ] Prepare for soft launch

**Deliverable**: Ready for beta testers

---

## 12. Success Metrics (MVP)

### Technical Metrics
- ✅ 2 test projects execute successfully
- ✅ Cost tracking accurate within 10%
- ✅ No crashes during normal operation
- ✅ All 5 CLI commands work correctly

### User Experience Metrics
- ✅ 3 beta users can use it without hand-holding
- ✅ Average time to first successful execution: <15 minutes
- ✅ Error messages are helpful (user feedback)

### Business Metrics
- ✅ Cost per phase: <$0.10 for simple features
- ✅ 50%+ cost savings vs using only Claude Sonnet
- ✅ Execution time: reasonable (few minutes per phase)

---

## 13. What We're Explicitly NOT Building (MVP)

To keep scope manageable:

**Features:**
- ❌ Parallel task execution
- ❌ Multiple agent types (Senior Dev, QA, Debugger, Documentation)
- ❌ Complex task routing algorithms
- ❌ Git integration (commits, branches)
- ❌ Test generation
- ❌ Debugging mode
- ❌ Interactive chat mode
- ❌ Plugin system
- ❌ Configuration UI
- ❌ Web interface

**Integrations:**
- ❌ IDE plugins
- ❌ CI/CD integration
- ❌ Cloud deployment
- ❌ Team collaboration

**Advanced Features:**
- ❌ Multi-model fallbacks
- ❌ Adaptive learning
- ❌ Custom agent training
- ❌ Performance optimization

**These are for Phase 2+**

---

## 14. Known Limitations (MVP)

Be transparent about what won't work well:

1. **Simple tasks only**: Complex features will likely fail
2. **No security features**: Don't use for auth, payments, crypto
3. **No testing**: Won't generate tests (manual testing required)
4. **Sequential only**: One task at a time (can be slow)
5. **Limited context**: Large projects may exceed token limits
6. **No error recovery**: If a task fails, manual intervention needed
7. **No rollback**: Can't undo changes automatically
8. **Basic validation**: Won't catch all errors before execution

**This is OK for MVP!** We're proving the concept, not building production software.

---

## 15. Launch Plan (Soft Launch)

### Pre-Launch Checklist
- [ ] MVP features complete
- [ ] 2 example projects working
- [ ] README with quick start
- [ ] 5-minute demo video
- [ ] GitHub repo public

### Week 0: Beta Testing
- [ ] Share with 3-5 developer friends
- [ ] Collect feedback
- [ ] Fix critical bugs
- [ ] Improve error messages based on feedback

### Week 1: Soft Launch
- [ ] Post to Show HN with honest "MVP/prototype" framing
- [ ] Share on Twitter with demo video
- [ ] Post in r/SideProject (not r/programming yet)
- [ ] Monitor feedback closely

### Week 2-4: Iterate
- [ ] Fix bugs reported by users
- [ ] Improve documentation based on questions
- [ ] Plan Phase 2 features based on real usage

**Goal**: 10-20 people try it, 3-5 use it successfully

---

## 16. Risk Mitigation

### Technical Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| LLM generates invalid JSON | High | Medium | Retry with better prompt, show friendly error |
| DeepSeek quality is poor | Medium | High | Allow model override in config, have Claude fallback |
| Costs higher than expected | Medium | Medium | Add budget limits, warn users |
| Token limits exceeded | Medium | Low | Chunk large phases into smaller ones |

### Product Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Users don't create good docs | High | High | Provide excellent templates and examples |
| MVP is too limited | Medium | Medium | Set expectations: "This is a prototype" |
| Competition launches first | Low | Low | Our angle is cost optimization, stay focused |
| No one uses it | Medium | High | Quick iteration based on feedback |

---

## 17. Open Questions (To Resolve During Development)

1. **How much context to include in prompts?**
   - Option A: Full project context (expensive but accurate)
   - Option B: Only relevant files (cheap but might miss dependencies)
   - **Decision**: Start with relevant files only, add context if needed

2. **How to handle file conflicts?**
   - Option A: Always ask user
   - Option B: Overwrite with backup
   - Option C: Skip conflicting tasks
   - **Decision**: Ask user (safest for MVP)

3. **When to use Coordinator vs Junior Developer?**
   - Currently: Coordinator for planning only
   - Alternative: Coordinator reviews each task output
   - **Decision**: Keep simple - Coordinator plans, Junior Dev executes, Coordinator reviews at end

4. **How much to show in terminal?**
   - Option A: Minimal (just progress)
   - Option B: Verbose (full LLM responses)
   - Option C: Configurable
   - **Decision**: Minimal by default, add --verbose flag

---

## 18. Appendix

### 18.1 Example development-phases.md

```markdown
# Development Phases

## Phase 1: User Model and Basic CRUD

### Overview
Create a simple User model and basic CRUD endpoints.

### Tasks
- Create User model with id, email, name fields
- Create POST /api/users endpoint (create user)
- Create GET /api/users/:id endpoint (get user)
- Create GET /api/users endpoint (list all users)
- Create PUT /api/users/:id endpoint (update user)
- Create DELETE /api/users/:id endpoint (delete user)

### Files to Create
- src/models/User.ts
- src/routes/users.ts
- src/controllers/userController.ts

### Success Criteria
- All CRUD operations work correctly
- User data persists to database
- API returns proper status codes
```

### 18.2 Sample Prompts

**Coordinator Planning Prompt:**
```
You are a software project coordinator. Read the following phase description 
and break it into specific, actionable tasks.

Phase Description:
{phase_doc}

For each task, specify:
1. What exactly needs to be done (be specific)
2. Task type (CREATE_FILE, MODIFY_FILE, CREATE_MODEL, or CREATE_API)
3. Which files are involved (exact paths)
4. Complexity (simple/medium/complex)

Return ONLY a JSON array with no additional text:
[
  {
    "description": "...",
    "type": "...",
    "files": [...],
    "complexity": "..."
  }
]

Keep tasks small and focused. Each task should do one thing well.
```

**Junior Developer Execution Prompt:**
```
You are a junior developer. Complete this task:

Task: {task_description}
Type: {task_type}
Files: {files}

Project Context:
{relevant_files_content}

Requirements:
- Write clean, well-commented code
- Follow the existing code style
- Keep it simple and straightforward
- Don't over-engineer

Return ONLY the code to be written to the file. No explanations.
No markdown code blocks. Just the raw code.
```

### 18.3 Installation Instructions (Draft)

```bash
# Install from PyPI (future)
pip install crew-coder

# Or install from source
git clone https://github.com/yourname/crew-coder
cd crew-coder
pip install -e .

# Set up API keys
export OPENAI_API_KEY="your-openai-key-here"
export OPENROUTER_API_KEY="your-openrouter-key-here"

# Verify installation
crew-coder --version
```

### 18.4 Model Pricing Reference

| Model | Provider | Input $/1M tokens | Output $/1M tokens |
|-------|----------|-------------------|-------------------|
| GPT-4o | OpenAI | $2.50 | $10.00 |
| DeepSeek Coder v3 | DeepSeek | $0.14 | $0.28 |

**Cost examples:**
- Planning a 5-task phase: ~$0.004 (Coordinator with GPT-4o)
- Executing 5 simple tasks: ~$0.010 (Junior Dev with DeepSeek)
- Total per phase: ~$0.014 (1.4 cents)

---

## 19. Next Steps After MVP

Once MVP is stable and tested:

**Phase 2 (Weeks 7-10):**
- Add Senior Developer agent for complex tasks
- Add QA Engineer for test generation
- Improve task routing logic
- Add `--parallel` flag for parallel execution
- Git integration (auto-commits)

**Phase 3 (Weeks 11-14):**
- Add Debugger agent
- Add Documentation agent
- Interactive chat mode
- Error recovery and retry logic
- Performance optimizations

**Phase 4 (Weeks 15+):**
- Plugin system
- IDE integration
- Web UI
- Team features

**But first: Make MVP work!**

---

## 20. Definition of Done (MVP)

The MVP is complete when:

- [ ] All 5 CLI commands work correctly
- [ ] 2 test projects execute successfully without crashes
- [ ] Cost tracking is accurate
- [ ] Error messages are helpful
- [ ] README explains how to use it
- [ ] 3 beta users successfully use it
- [ ] No critical bugs
- [ ] Code is on GitHub
- [ ] Ready for soft launch

**Estimated completion: 6 weeks**

---

**End of MVP PRD**

*This is a living document. Update as we learn during development.*