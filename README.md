# Claude Cron Scheduler

A Python library for creating and managing system-based cron jobs. Enables scheduling tasks that run even when Claude Code isn't active.

## Problem It Solves

Claude Code runs when you invoke it, but what about tasks that need to run at specific times when you're not using Claude?

**Without cron scheduler:**
- ❌ Tasks only run when Claude is active
- ❌ No persistence across sessions
- ❌ Can't schedule future work
- ❌ No automated recurring workflows

**With cron scheduler:**
- ✅ Tasks run via system cron service
- ✅ Persists when Claude isn't running
- ✅ Full scheduling flexibility
- ✅ Automated recurring workflows

## Installation

### Via pip

```bash
pip install claude-cron-scheduler
```

### Manual

```bash
git clone https://github.com/jpengclaw/claude-cron-scheduler.git
cd claude-cron-scheduler
pip install -e .
```

## Quick Start

```python
from claude_cron_scheduler import CronScheduler

scheduler = CronScheduler()

# Schedule daily backup
task = scheduler.schedule_task(
    name="daily-backup",
    command="python3 /home/user/backup.py",
    schedule="daily",
    time="02:00"
)

print(f"Scheduled: {task.schedule}")
```

## Schedule Types

### One-Time (At)

```python
scheduler.schedule_task(
    name="reminder",
    command="echo 'Reminder!' | mail user@example.com",
    schedule="at",
    at_time="2026-02-27T14:30:00Z"
)
```

### Every X Minutes/Hours

```python
# Every 15 minutes
scheduler.schedule_task(
    name="check",
    command="./check.sh",
    schedule="every",
    minutes=15
)

# Every 2 hours
scheduler.schedule_task(
    name="hourly",
    command="./hourly.sh",
    schedule="every",
    hours=2
)
```

### Daily

```python
scheduler.schedule_task(
    name="daily-report",
    command="python3 /home/user/report.py",
    schedule="daily",
    time="08:00"
)
```

### Weekly

```python
scheduler.schedule_task(
    name="weekly-cleanup",
    command="python3 /home/user/cleanup.py",
    schedule="weekly",
    day="sunday",
    time="03:00"
)
```

### Monthly

```python
scheduler.schedule_task(
    name="monthly-report",
    command="python3 /home/user/report.py",
    schedule="monthly",
    date=1,
    time="00:00"
)
```

### Custom Cron Expression

```python
# Every hour on weekdays
scheduler.schedule_task(
    name="weekday-check",
    command="./check.sh",
    schedule="cron",
    cron_expression="0 9-17 * * 1-5"
)

# Every 5 minutes
scheduler.schedule_task(
    name="frequent",
    command="./check.sh",
    schedule="cron",
    cron_expression="*/5 * * * *"
)
```

## Task Management

### List All Tasks

```python
tasks = scheduler.list_tasks()
for task in tasks:
    print(f"{task['name']}: {task['schedule']}")
```

### Get Task Details

```python
task = scheduler.get_task("daily-backup")
print(task['command'])
print(task['schedule'])
```

### Remove Task

```python
scheduler.remove_task("old-task")
```

### Update Task

```python
scheduler.update_task(
    name="daily-backup",
    new_time="03:00"
)
```

## CLI Tools

### Python API (Recommended)

```python
from claude_cron_scheduler import schedule_task, list_tasks, remove_task

# Schedule
schedule_task(name="daily", command="./task.sh", schedule="daily", time="10:00")

# List
tasks = list_tasks()

# Remove
remove_task("old-task")
```

## Cron Expression Reference

Format: `minute hour day month weekday`

| Field | Range | Description |
|-------|-------|-------------|
| minute | 0-59 | Minute of hour |
| hour | 0-23 | Hour of day |
| day | 1-31 | Day of month |
| month | 1-12 | Month |
| weekday | 0-7 | Day of week (0=Sun) |

### Examples

```
* * * * *       # Every minute
0 * * * *       # Every hour
0 0 * * *       # Daily at midnight
0 0 * * 0       # Weekly on Sunday
0 0 1 * *       # Monthly on 1st
*/5 * * * *      # Every 5 minutes
0 9-17 * * 1-5  # Every hour 9-5 weekdays
```

## Use Cases

### Content Publishing

```python
# Daily content at 10 AM
scheduler.schedule_task(
    name="publish-content",
    command="python3 /home/user/publish.py",
    schedule="daily",
    time="10:00"
)
```

### Data Collection

```python
# Collect data every hour
scheduler.schedule_task(
    name="collect-data",
    command="python3 /home/user/collect.py",
    schedule="every",
    hours=1
)
```

### Monitoring

```python
# Health check every 5 minutes
scheduler.schedule_task(
    name="health-check",
    command="python3 /home/user/health.py",
    schedule="cron",
    cron_expression="*/5 * * * *"
)
```

### Maintenance

```python
# Weekly cleanup
scheduler.schedule_task(
    name="cleanup",
    command="python3 /home/user/cleanup.py",
    schedule="weekly",
    day="sunday",
    time="02:00"
)
```

## Error Handling

```python
from claude_cron_scheduler import CronScheduler, SchedulerError, ValidationError

scheduler = CronScheduler()

try:
    scheduler.schedule_task(
        name="task",
        command="./script.sh",
        schedule="daily",
        time="10:00"
    )
except ValidationError as e:
    print(f"Invalid input: {e}")
except SchedulerError as e:
    print(f"Scheduling failed: {e}")
```

## Features

- ✅ One-time scheduling
- ✅ Recurring schedules (every, daily, weekly, monthly)
- ✅ Custom cron expressions
- ✅ Task listing and management
- ✅ Automatic logging
- ✅ Error handling
- ✅ Zero external dependencies

## Requirements

- Python 3.8+
- Access to crontab (Unix/Linux/macOS)

## License

MIT License

## Support

- Issues: https://github.com/jpengclaw/claude-cron-scheduler/issues