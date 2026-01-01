# Knowledge Work Nudger 🧠

A simple CLI tool to help you allocate attention to your intellectual work projects at the right cadence. Perfect for managing study projects and creative work across multiple initiatives.

## Overview

This tool helps you answer the daily question: "What should I work on next?" It tracks your study and create projects, their desired cadence, and nudges you to work on the most urgent items based on when you last worked on them.

## Features

- 📚 **Study Projects**: Track learning activities like courses, books, papers, and daily practice
- 🔨 **Create Projects**: Manage coding projects, writing, and other creative work
- ⏰ **Cadence Tracking**: Define how often you want to work on each project (daily, weekly, biweekly, monthly)
- 🎯 **Priority System**: Assign priorities (1-5) to differentiate importance
- 🚨 **Overdue Alerts**: See which projects need attention with visual warnings
- 💬 **Interactive Mode**: Get personalized recommendations based on quick check-ins
- 📊 **Project Management**: Add, list, update status, and track progress on projects

## Installation

```bash
# Install in development mode
pip install -e .
```

## Quick Start

```bash
# Initialize with example projects
vibe init

# Get nudged on what to work on
vibe nudge

# List all projects
vibe list

# Mark a project as worked on
vibe worked "Math Academy Daily"

# Add a new project
vibe add "New Project Name"
```

## Commands

### `vibe nudge`

Get personalized recommendations on what to work on next. In interactive mode, it asks about:
- Daily commitments completion
- Your current energy level (focused/exploratory/low-energy)
- How much time you have available (short/medium/long)

Then shows top recommendations for both study and create work.

```bash
# Interactive mode (default)
vibe nudge

# Non-interactive mode
vibe nudge --no-interactive
```

### `vibe list`

Display all your active projects in a table with their status, cadence, priority, and overdue warnings.

```bash
# Show active projects only
vibe list

# Show all projects including paused/completed
vibe list --all
```

### `vibe add <name>`

Add a new project interactively. You'll be prompted for:
- Project type (study/create)
- Description
- Cadence (daily/weekly/biweekly/monthly)
- Priority (1-5, where 1 is highest)
- Optional notes

```bash
vibe add "Deep Learning Course"
```

### `vibe worked <name>`

Mark a project as worked on today. This updates the "last worked" timestamp.

```bash
vibe worked "Math Academy Daily"
```

### `vibe status <name> <status>`

Change a project's status. Valid statuses: `active`, `paused`, `completed`, `archived`

```bash
vibe status "Old Project" completed
```

### `vibe init`

Initialize the projects file with example projects. Useful for first-time setup.

```bash
vibe init
```

## Project Configuration

Projects are stored in `~/.vibe_projects.json` by default. You can specify a different location with `--projects-file`.

### Project Structure

```json
{
  "name": "Project Name",
  "type": "study",  // or "create"
  "description": "What this project is about",
  "cadence": "weekly",  // daily, weekly, biweekly, monthly
  "priority": 1,  // 1-5, where 1 is highest
  "status": "active",  // active, paused, completed, archived
  "notes": "Additional notes",
  "last_worked": "2026-01-01T10:00:00",  // ISO timestamp
  "created_at": "2026-01-01T09:00:00"
}
```

## Use Cases

### Daily Study Routine
```bash
# Morning: Get recommendations
vibe nudge

# After working: Mark completion
vibe worked "Math Academy Daily"
vibe worked "Deeplearning.ai Course"
```

### Managing Multiple Projects
```bash
# Add new coding project
vibe add "API Integration Tool"
# Type: create
# Cadence: weekly
# Priority: 2

# Check all projects
vibe list

# Pause low-priority work
vibe status "Side Project" paused
```

### Weekly Planning
```bash
# See what's overdue
vibe list

# Get top recommendations
vibe nudge --no-interactive
```

## Prioritization Algorithm

The tool calculates an urgency score for each project based on:
1. **Priority**: Higher priority (lower number) increases urgency
2. **Time Since Last Work**: Projects worked longer ago are more urgent
3. **Cadence**: Projects are considered overdue based on their cadence

Daily projects that haven't been worked on today will appear at the top. Weekly projects become increasingly urgent as the week progresses without attention.

## Example Workflow

Imagine you're managing these projects:
- **Math Academy Daily** (study, daily, priority 1)
- **Deeplearning.ai Course** (study, weekly, priority 1)
- **Deep Learning Book** (study, weekly, priority 2)
- **Coding Project 1** (create, weekly, priority 1)
- **Coding Project 2** (create, weekly, priority 2)

Thursday morning, you sit down with coffee:

```bash
$ vibe nudge

🧠 Knowledge Work Nudger
Good morning! Let's figure out what to work on.

Quick check-in:
  Did you work on 'Math Academy Daily' today? [y/n]: n

How's your energy?
  Choose your current state [focused/exploratory/low-energy]: focused

How much time do you have?
  [short/medium/long]: medium

📌 Recommended next actions:

╭─ 📚 Study ─╮
│ Math Academy Daily
│ Daily math practice and study
│
│ Last worked: 1 days ago
│ Cadence: daily
│ Priority: ⭐
╰────────────╯

╭─ 🔨 Create ─╮
│ Coding Project 1
│ Building a web scraper
│
│ Last worked: 5 days ago
│ Cadence: weekly
│ Priority: ⭐
╰──────────────╯
```

## Advanced Usage

### Custom Projects File Location

```bash
# Use Obsidian vault or custom location
vibe nudge --projects-file ~/obsidian/projects.json
vibe list --projects-file ~/Documents/work-projects.json
```

### Integration Ideas

- **Obsidian**: Store projects.json in your vault and edit with Obsidian
- **Cron Job**: Schedule daily nudges via email/notification
- **Git Hook**: Automatically mark coding projects as worked when you commit
- **Alfred/Raycast**: Create custom workflows for quick access

## Development

Built with:
- **Typer**: CLI framework
- **Rich**: Beautiful terminal formatting
- **Pydantic**: Data validation and serialization
- **DSPy**: (Future) AI-powered recommendations

## License

ISC
