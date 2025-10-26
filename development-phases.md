# Crew Coder MVP - Development Phases

**Project:** Crew Coder MVP (Two-Agent CLI Tool)  
**Timeline:** 4-6 weeks  
**Development Tool:** Claude Code  
**Tech Stack:** Python 3.10+, Typer, Rich, OpenAI SDK, OpenRouter SDK, SQLite

---

## Phase 1: Project Foundation & CLI Setup

**Duration:** Week 1-2  
**Goal:** Set up project structure, basic CLI, and configuration management

### Tasks

#### 1.1 Initialize Python Project Structure
- Create project directory with standard Python layout
- Set up `pyproject.toml` with dependencies:
  - typer[all]>=0.9.0
  - rich>=13.0.0
  - openai>=1.0.0
  - httpx>=0.25.0 (for OpenRouter)
  - python-dotenv>=1.0.0
- Create src/ directory with all submodules
- Set up .gitignore, README.md
- Initialize git repository

**Files to Create:**
- pyproject.toml
- README.md
- .gitignore
- src/__init__.py
- src/main.py
- src/agents/__init__.py
- src/core/__init__.py
- src/models/__init__.py
- src/tracking/__init__.py
- src/utils/__init__.py

#### 1.2 Implement Basic CLI with Typer
- Create main.py with Typer app
- Implement 5 command stubs:
  - `crew-coder init`
  - `crew-coder plan <phase-name>`
  - `crew-coder execute <phase-name>`
  - `crew-coder status`
  - `crew-coder costs`
- Add --help documentation for each command
- Set up Rich console for pretty output

**Files to Create:**
- src/main.py (CLI entry point)
- src/utils/display.py (Rich console helpers)

#### 1.3 Configuration Management
- Create Config class to handle config.json
- Implement environment variable loading (.env support)
- Add validation for required API keys (OPENAI_API_KEY, OPENROUTER_API_KEY)
- Create default config template

**Files to Create:**
- src/utils/config.py
- .env.example

#### 1.4 Implement `crew-coder init` Command
- Scan current directory for documentation files (PRD.md, development-phases.md)
- Create .crew-coder/ directory structure
- Generate config.json with defaults
- Detect project type (Node.js, Python, or other)
- Create initial state.json
- Initialize SQLite database (costs.db)
- Display success message with next steps

**Files to Create:**
- src/core/init.py

#### 1.5 File Operations Helper
- Create FileHandler class for reading/writing files
- Implement safe file operations (check permissions, create backups)
- Add directory scanning utilities
- Create helper to parse markdown documentation files

**Files to Create:**
- src/core/file_handler.py

### Success Criteria
- ✅ Can run `crew-coder --help` and see all commands
- ✅ Can run `crew-coder init` and it creates .crew-coder/ directory
- ✅ Configuration loads from environment variables
- ✅ Rich console displays formatted output
- ✅ Project structure is clean and organized

### Testing
- Manual testing: Run init in a test directory
- Verify all files are created correctly
- Check error messages when documentation files are missing

---

## Phase 2: LLM Integration & Data Models

**Duration:** Week 2-3  
**Goal:** Implement LLM clients and core data models

### Tasks

#### 2.1 Create Core Data Models
- Implement Task dataclass with all fields
- Implement Plan dataclass
- Implement ExecutionState dataclass
- Add TaskType and TaskStatus enums
- Add JSON serialization/deserialization methods

**Files to Create:**
- src/models/task.py
- src/models/plan.py
- src/models/execution.py

#### 2.2 Implement LLM Interface for OpenAI
- Create OpenAI client wrapper
- Implement call_openai() function
- Add token counting and cost calculation
- Handle API errors with retries (exponential backoff)
- Add timeout handling

**Files to Create:**
- src/utils/llm.py (OpenAI client)

#### 2.3 Implement LLM Interface for OpenRouter
- Create OpenRouter client using httpx
- Implement call_openrouter() function
- Add token counting and cost calculation
- Handle API errors with retries
- Add timeout handling

**Files to Modify:**
- src/utils/llm.py (add OpenRouter client)

#### 2.4 Create Unified LLM Interface
- Create call_llm() function that routes to correct provider
- Add provider parameter ("openai" or "openrouter")
- Implement cost calculation for both providers
- Add comprehensive error handling

**Files to Modify:**
- src/utils/llm.py

#### 2.5 SQLite Cost Tracking Database
- Create database schema (executions, tasks, api_calls tables)
- Implement CostTracker class
- Add methods: record_execution, record_task_cost, get_total_cost
- Create database initialization script
- Add query methods for cost reporting

**Files to Create:**
- src/tracking/cost_tracker.py
- src/tracking/schema.sql

### Success Criteria
- ✅ Can make API calls to OpenAI (GPT-4o)
- ✅ Can make API calls to OpenRouter (DeepSeek)
- ✅ Token usage and costs are calculated correctly
- ✅ Data models serialize to/from JSON properly
- ✅ SQLite database is created and can store cost data

### Testing
- Unit tests for data models (JSON serialization)
- Integration test: Make real API call and verify token counting
- Test cost calculation accuracy
- Test database operations

---

## Phase 3: Planning System (Coordinator Agent)

**Duration:** Week 3  
**Goal:** Implement the Coordinator agent and planning workflow

### Tasks

#### 3.1 Documentation Parser
- Create parser for development-phases.md
- Extract phase sections by name
- Parse phase structure (overview, tasks, files, success criteria)
- Handle markdown formatting
- Return structured phase data

**Files to Create:**
- src/core/doc_parser.py

#### 3.2 Implement Coordinator Agent
- Create Coordinator class
- Implement plan_phase() method
- Build prompt for GPT-4o to generate task list
- Parse JSON response from LLM
- Handle invalid JSON (retry logic)
- Create Task objects from LLM response

**Files to Create:**
- src/agents/coordinator.py

#### 3.3 Task Complexity Estimation
- Implement simple complexity estimation
- Check for security keywords (auth, payment, crypto)
- Estimate token usage based on task type
- Calculate estimated cost per task

**Files to Create:**
- src/core/complexity.py

#### 3.4 Implement `crew-coder plan` Command
- Load and parse development-phases.md
- Extract requested phase
- Call Coordinator to generate task list
- Calculate total estimated cost
- Display plan in formatted table (Rich)
- Save plan to .crew-coder/plans/<phase>.json
- Handle errors gracefully

**Files to Create:**
- src/core/planner.py

#### 3.5 Coordinator Review Function
- Implement review_execution() method in Coordinator
- Build summary of completed tasks
- Send to GPT-4o for review
- Parse and return review text

**Files to Modify:**
- src/agents/coordinator.py

### Success Criteria
- ✅ Can parse development-phases.md correctly
- ✅ Coordinator generates valid task lists from documentation
- ✅ `crew-coder plan phase1` command works end-to-end
- ✅ Plans are saved as JSON and can be loaded
- ✅ Cost estimation is reasonable

### Testing
- Create test development-phases.md
- Test parsing with various markdown formats
- Test Coordinator with sample phase descriptions
- Verify JSON output is valid and parseable
- Test error handling (invalid phase name, bad documentation)

---

## Phase 4: Execution System (Junior Developer Agent)

**Duration:** Week 4  
**Goal:** Implement task execution with Junior Developer agent

### Tasks

#### 4.1 Implement Junior Developer Agent
- Create JuniorDeveloper class
- Implement execute_task() method
- Build execution prompts for DeepSeek
- Handle different task types (CREATE_FILE, MODIFY_FILE, CREATE_MODEL, CREATE_API)
- Parse code output from LLM
- Handle code blocks in LLM responses

**Files to Create:**
- src/agents/junior_dev.py

#### 4.2 Context Builder
- Create function to gather relevant project context
- Read existing files that task depends on
- Build context string for LLM prompt
- Limit context size to avoid token limits
- Prioritize most relevant files

**Files to Create:**
- src/core/context_builder.py

#### 4.3 Task Executor
- Create TaskExecutor class
- Implement execute_single_task() method
- Call Junior Developer agent
- Write output to files
- Track execution time and cost
- Update task status
- Save checkpoints after each task

**Files to Create:**
- src/core/executor.py

#### 4.4 Implement `crew-coder execute` Command
- Load plan from JSON
- Display plan summary
- Ask for user confirmation (y/N prompt)
- Execute tasks sequentially
- Display progress with Rich (progress bar, live updates)
- Handle file conflicts (ask user to overwrite/skip)
- Track costs in real-time
- Call Coordinator for final review
- Save execution log
- Handle Ctrl+C gracefully (save state)

**Files to Modify:**
- src/core/executor.py
- src/main.py

#### 4.5 Execution State Management
- Implement state saving/loading
- Track current phase and task index
- Enable resume from last checkpoint
- Update state.json after each task

**Files to Create:**
- src/tracking/state_manager.py

### Success Criteria
- ✅ Junior Developer generates valid code
- ✅ Files are created/modified correctly
- ✅ `crew-coder execute phase1` works end-to-end
- ✅ Progress is displayed clearly with Rich
- ✅ Costs are tracked accurately
- ✅ Can interrupt and resume execution
- ✅ Coordinator provides final review

### Testing
- Create minimal test project with simple tasks
- Test file creation (new files)
- Test file modification (existing files)
- Test error recovery (LLM failure, file conflicts)
- Test cost tracking accuracy
- Manual test: Complete phase execution

---

## Phase 5: Status/Costs Commands & Polish

**Duration:** Week 5-6  
**Goal:** Implement remaining commands, polish UX, and prepare for launch

### Tasks

#### 5.1 Implement `crew-coder status` Command
- Read state.json
- Display current phase and progress
- Show recent activity
- Display cost summary
- Show last few completed tasks
- Format output with Rich

**Files to Create:**
- src/core/status.py

#### 5.2 Implement `crew-coder costs` Command
- Query cost database
- Calculate breakdown by agent, phase, and task type
- Display formatted cost report with Rich tables
- Add time-series view (costs over time)
- Implement --export flag to generate CSV

**Files to Create:**
- src/core/costs.py

#### 5.3 Error Handling & User Experience
- Improve all error messages (make them helpful)
- Add validation for user inputs
- Implement --dry-run flag for execute command
- Add --auto-approve flag for execute command
- Add --verbose flag for debugging
- Improve progress indicators and status updates

**Files to Modify:**
- All core modules
- src/utils/display.py

#### 5.4 Documentation & Examples
- Write comprehensive README.md with:
  - Installation instructions
  - Quick start guide
  - Command reference
  - Example usage
  - Troubleshooting
- Create example project with:
  - Sample PRD.md
  - Sample development-phases.md
  - Expected output

**Files to Create:**
- README.md
- EXAMPLES.md
- examples/simple-api/PRD.md
- examples/simple-api/development-phases.md
- examples/todo-api/PRD.md
- examples/todo-api/development-phases.md

#### 5.5 Testing & Bug Fixes
- Create unit tests for critical functions
- Test with 2 complete example projects
- Fix bugs discovered during testing
- Test error scenarios
- Validate cost calculations
- Test on clean environment

**Files to Create:**
- tests/test_models.py
- tests/test_planner.py
- tests/test_executor.py
- tests/test_cost_tracker.py
- tests/fixtures/sample-project/

#### 5.6 Logging System
- Add execution logging
- Log all LLM calls with tokens and costs
- Log file operations
- Save logs to .crew-coder/logs/
- Add log rotation

**Files to Create:**
- src/tracking/logger.py

#### 5.7 Package Configuration
- Finalize pyproject.toml
- Add entry point for CLI command
- Set up proper versioning
- Add license file
- Prepare for PyPI publishing (future)

**Files to Modify:**
- pyproject.toml
- Add LICENSE file

### Success Criteria
- ✅ All 5 CLI commands work perfectly
- ✅ Error messages are clear and helpful
- ✅ Documentation is complete and accurate
- ✅ 2 example projects execute successfully
- ✅ Cost tracking is accurate (±5%)
- ✅ No critical bugs
- ✅ Code is clean and well-commented
- ✅ Ready for beta testing

### Testing
- Complete end-to-end test with example projects
- Test all error scenarios
- Verify all commands with various inputs
- Test cost tracking accuracy
- Beta test with 2-3 developers

---

## Post-Implementation: Launch Preparation

### Final Checklist
- [ ] All features implemented and tested
- [ ] Documentation complete
- [ ] Example projects work
- [ ] Error handling is robust
- [ ] Cost tracking validated
- [ ] README has clear quick start
- [ ] GitHub repository created and public
- [ ] API keys properly handled (no hardcoding)
- [ ] Code is well-commented
- [ ] Git history is clean

### Soft Launch Plan
1. Test with 3-5 developer friends
2. Collect initial feedback
3. Fix critical bugs
4. Post to Show HN
5. Share on Twitter/Reddit
6. Monitor usage and iterate

---

## Development Notes

### Key Dependencies
```toml
[tool.poetry.dependencies]
python = "^3.10"
typer = {extras = ["all"], version = "^0.9.0"}
rich = "^13.0.0"
openai = "^1.0.0"
httpx = "^0.25.0"
python-dotenv = "^1.0.0"
```

### Environment Variables Required
```bash
OPENAI_API_KEY=sk-...
OPENROUTER_API_KEY=sk-...
```

### Project Structure (Final)
```
crew-coder/
├── src/
│   ├── main.py                    # CLI entry point
│   ├── agents/
│   │   ├── coordinator.py         # GPT-4o planning agent
│   │   └── junior_dev.py          # DeepSeek execution agent
│   ├── core/
│   │   ├── init.py                # Init command
│   │   ├── planner.py             # Plan command
│   │   ├── executor.py            # Execute command
│   │   ├── status.py              # Status command
│   │   ├── costs.py               # Costs command
│   │   ├── file_handler.py        # File operations
│   │   ├── doc_parser.py          # Parse markdown docs
│   │   ├── context_builder.py     # Build LLM context
│   │   └── complexity.py          # Task complexity estimation
│   ├── models/
│   │   ├── task.py                # Task dataclass
│   │   ├── plan.py                # Plan dataclass
│   │   └── execution.py           # ExecutionState dataclass
│   ├── tracking/
│   │   ├── cost_tracker.py        # SQLite cost tracking
│   │   ├── logger.py              # Execution logging
│   │   └── state_manager.py       # State management
│   └── utils/
│       ├── llm.py                 # OpenAI + OpenRouter clients
│       ├── config.py              # Configuration management
│       └── display.py             # Rich console helpers
├── tests/
├── examples/
├── pyproject.toml
├── README.md
└── LICENSE
```

### Development Guidelines
- Write clear, simple code (this is MVP)
- Comment complex logic
- Use type hints everywhere
- Handle errors gracefully with helpful messages
- Test after each phase
- Commit frequently with good messages
- Use Rich for all terminal output
- Keep functions small and focused

### Known Limitations (Document These)
- Sequential execution only (no parallel)
- Simple tasks only (CRUD, models, basic features)
- No git integration (manual commits)
- No test generation
- Limited context (token limits)
- Basic error recovery

---

## Estimated Timeline Summary

- **Phase 1:** 1-2 weeks (Foundation)
- **Phase 2:** 1 week (LLM Integration)
- **Phase 3:** 1 week (Planning System)
- **Phase 4:** 1 week (Execution System)
- **Phase 5:** 1-2 weeks (Polish & Testing)

**Total:** 4-6 weeks for complete MVP

---

**Ready to build! 🚀**

*Use Claude Code to implement each phase sequentially. Test thoroughly after each phase before moving to the next.*