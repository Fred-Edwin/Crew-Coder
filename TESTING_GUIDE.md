# Crew Coder Testing Guide

This guide will walk you through testing all features of Crew Coder MVP.

## Prerequisites

1. **API Keys Set Up**
   - OpenAI API key in `.env` file
   - OpenRouter API key in `.env` file
   - Both keys must be valid with available credits

2. **Installation Complete**
   ```bash
   pip install -e .
   ```

3. **Verify Installation**
   ```bash
   crew-coder --help
   ```

   You should see all 5 commands listed.

## Test Scenario 1: Simple Project Setup

### Step 1: Create a Test Project Directory

```bash
mkdir test-project
cd test-project
```

### Step 2: Create Documentation Files

**PRD.md:**
```markdown
# Simple Todo API

A basic REST API for managing todos.

## Features
- Create todos
- List todos
- Mark todos as complete
- Delete todos

## Tech Stack
- Node.js
- Express
- TypeScript
```

**development-phases.md:**
```markdown
# Development Phases

## Phase 1: Todo Model

### Overview
Create the basic Todo data model.

### Tasks
- Create Todo interface with id, title, completed, and createdAt fields
- Add TypeScript type definitions
- Export Todo type from index file

### Files to Create/Modify
- src/types/Todo.ts
- src/types/index.ts

### Success Criteria
- Todo interface has all required fields
- Types are properly exported
- TypeScript compilation works

## Phase 2: Todo API Endpoints

### Overview
Implement basic CRUD endpoints for todos.

### Tasks
- Create GET /api/todos endpoint to list all todos
- Create POST /api/todos endpoint to create a todo
- Create PUT /api/todos/:id endpoint to update a todo
- Create DELETE /api/todos/:id endpoint to delete a todo

### Files to Create/Modify
- src/routes/todos.ts
- src/controllers/todoController.ts

### Success Criteria
- All CRUD operations work correctly
- Proper HTTP status codes returned
- Input validation in place
```

### Step 3: Initialize Crew Coder

```bash
crew-coder init
```

**Expected Output:**
- ✅ Found documentation files (PRD.md, development-phases.md)
- ✅ Detected project type (or "unknown" if no package.json)
- ✅ Created `.crew-coder/` directory
- ✅ Created configuration file
- ✅ Created database
- ✅ Verified API keys

**Verify:**
```bash
ls -la .crew-coder/
# Should show: config.json, state.json, costs.db, plans/, logs/
```

### Step 4: Plan Phase 1

```bash
crew-coder plan "Phase 1"
```

**Expected Output:**
- ✅ Coordinator reads documentation
- ✅ Generates 3 tasks
- ✅ Shows task table with complexity levels
- ✅ Shows estimated cost (should be < $0.01)
- ✅ Saves plan to `.crew-coder/plans/phase_1.json`

**Verify:**
```bash
cat .crew-coder/plans/phase_1.json
# Should contain JSON with tasks array
```

### Step 5: Execute Phase 1 (Dry Run)

```bash
crew-coder execute "Phase 1" --dry-run
```

**Expected Output:**
- ✅ Shows what would be executed
- ✅ Lists all tasks with details
- ✅ Shows estimated cost
- ✅ No files are created

**Verify:**
```bash
ls src/types/
# Should not exist yet (dry run doesn't create files)
```

### Step 6: Execute Phase 1 (Real)

```bash
crew-coder execute "Phase 1" --auto-approve
```

**Expected Output:**
- ✅ Loads the plan
- ✅ Executes 3 tasks sequentially
- ✅ Shows progress for each task
- ✅ Junior Developer generates code
- ✅ Files are created
- ✅ Costs are tracked
- ✅ Coordinator provides review
- ✅ Shows execution summary

**Verify:**
```bash
# Check generated files
cat src/types/Todo.ts
cat src/types/index.ts

# Verify code quality
# - Should have proper TypeScript syntax
# - Should have comments
# - Should export correctly
```

### Step 7: Check Status

```bash
crew-coder status
```

**Expected Output:**
- ✅ Shows recent executions
- ✅ Shows total costs
- ✅ Shows tasks completed (should be 3)
- ✅ Shows Phase 1 as completed

### Step 8: Check Costs

```bash
crew-coder costs
```

**Expected Output:**
- ✅ Total spent (should be < $0.01)
- ✅ Breakdown by agent
  - Coordinator: ~30-40% (planning + review)
  - Junior Developer: ~60-70% (code generation)
- ✅ Breakdown by phase
  - Phase 1: All costs

### Step 9: Export Costs

```bash
crew-coder costs --export test-costs.csv
```

**Expected Output:**
- ✅ CSV file created
- ✅ Contains cost breakdown
- ✅ Contains execution history

**Verify:**
```bash
cat test-costs.csv
# Should contain CSV data with headers and cost info
```

### Step 10: Execute Phase 2

```bash
crew-coder plan "Phase 2"
crew-coder execute "Phase 2" -y
```

**Expected Output:**
- ✅ Plans 4 tasks for API endpoints
- ✅ Executes all tasks
- ✅ Creates controller and routes files
- ✅ Costs tracked separately

### Step 11: Final Status Check

```bash
crew-coder status
```

**Expected Output:**
- ✅ Shows 2 completed executions (Phase 1 and Phase 2)
- ✅ Total tasks completed: 7 (3 + 4)
- ✅ Total cost: Sum of both phases

## Test Scenario 2: Error Handling

### Test 1: Missing Documentation

```bash
# Create new directory without docs
mkdir test-no-docs
cd test-no-docs
crew-coder init
```

**Expected:**
- ❌ Error message about missing documentation
- Shows helpful message with example

### Test 2: Invalid Phase Name

```bash
crew-coder plan "Phase 99"
```

**Expected:**
- ❌ Error: Phase not found
- Lists available phases

### Test 3: Missing API Keys

```bash
# Temporarily rename .env
mv .env .env.backup
crew-coder init
```

**Expected:**
- ⚠️ Warning about missing API keys
- Still initializes but shows warnings

```bash
# Restore .env
mv .env.backup .env
```

### Test 4: Re-initialization

```bash
crew-coder init
```

**Expected:**
- ⚠️ Asks if you want to re-initialize
- Waits for confirmation

## Test Scenario 3: Code Quality Verification

### Check Generated Code Quality

After execution, manually verify:

1. **Syntax Correctness**
   ```bash
   # For TypeScript projects
   npx tsc --noEmit src/types/Todo.ts
   ```

2. **Code Structure**
   - ✅ Proper imports
   - ✅ Correct exports
   - ✅ Type definitions
   - ✅ Comments explaining code

3. **Framework Conventions**
   - ✅ Follows TypeScript conventions
   - ✅ Uses appropriate decorators (if applicable)
   - ✅ Proper error handling

### Example: Good Generated Code

```typescript
// src/types/Todo.ts
export interface Todo {
    id: string;
    title: string;
    completed: boolean;
    createdAt: Date;
}

// Export the Todo interface
export { Todo };
```

## Test Scenario 4: Cost Tracking Verification

### Verify Database Contents

```bash
cd .crew-coder
sqlite3 costs.db

# List all tables
.tables

# Check executions
SELECT * FROM executions;

# Check tasks
SELECT task_description, cost FROM tasks;

# Exit
.quit
```

**Expected:**
- ✅ 3 tables exist (executions, tasks, api_calls)
- ✅ Execution records with correct costs
- ✅ Task records with individual costs

## Test Scenario 5: Advanced Features

### Test Dry Run Mode

```bash
crew-coder execute "Phase 1" --dry-run
```

**Verify:**
- ✅ No files created
- ✅ No database entries added
- ✅ Shows what would happen

### Test Auto-Approve Flag

```bash
crew-coder execute "Phase 1" -y
```

**Verify:**
- ✅ No confirmation prompt
- ✅ Executes immediately

### Test Export Functionality

```bash
crew-coder costs --export detailed-report.csv
cat detailed-report.csv
```

**Verify:**
- ✅ CSV file created
- ✅ Contains detailed breakdown
- ✅ Includes all executions

## Performance Benchmarks

Expected performance for simple 3-task phase:

- **Planning time:** 5-10 seconds
- **Execution time:** 15-30 seconds (depending on task complexity)
- **Total cost:** $0.003 - $0.008
- **Files created:** 2-3
- **Database size:** < 100 KB

## Troubleshooting Tests

### If Planning Fails

1. Check Coordinator API key (OpenAI)
2. Verify documentation format
3. Check internet connection
4. Review error message

### If Execution Fails

1. Check Junior Developer API key (OpenRouter)
2. Verify model name in config: `deepseek/deepseek-chat`
3. Check OpenRouter credits
4. Review error in logs

### If Costs Don't Match

1. Check database: `sqlite3 .crew-coder/costs.db`
2. Verify pricing in `src/crew_coder/utils/llm.py`
3. Check for failed tasks (they still cost money)

## Success Criteria

After running all tests, you should have:

- ✅ All 5 commands working
- ✅ Generated code that compiles/runs
- ✅ Accurate cost tracking
- ✅ Helpful error messages
- ✅ Complete execution logs
- ✅ CSV export working
- ✅ Total cost < $0.02 for all tests

## Next Steps

Once testing is complete:

1. **Try Your Own Project**
   - Write your own PRD and phases
   - Test with real use case
   - Verify code quality

2. **Experiment with Different Tasks**
   - Try different programming languages
   - Test various task types
   - See how complexity affects costs

3. **Monitor Costs**
   - Track spending over time
   - Compare vs manual coding time
   - Calculate ROI

## Common Test Results

### Expected Costs (as of testing)

| Scenario | Planning | Execution | Total |
|----------|----------|-----------|-------|
| 3 simple tasks | $0.0026 | $0.0019 | $0.0045 |
| 4 medium tasks | $0.0035 | $0.0042 | $0.0077 |
| Mixed complexity | $0.0040 | $0.0055 | $0.0095 |

### Expected Code Quality

- **TypeScript:** 8/10 - Excellent syntax, good practices
- **JavaScript:** 7/10 - Clean code, may need minor fixes
- **Python:** 8/10 - PEP 8 compliant, good structure
- **Other:** Varies - Test thoroughly

## Reporting Issues

If you find bugs during testing:

1. Note the exact command used
2. Save the error message
3. Check `.crew-coder/logs/` for details
4. Note your API provider and model
5. Report with reproduction steps

---

**Happy Testing! 🧪**
