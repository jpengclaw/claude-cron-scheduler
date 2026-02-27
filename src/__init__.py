"""
Claude Cron Scheduler

A Python library for creating and managing system-based cron jobs.
Use with Claude Code to schedule tasks that run even when Claude isn't active.

Usage:
    from claude_cron_scheduler import CronScheduler
    
    scheduler = CronScheduler()
    scheduler.schedule_task(
        name="daily-backup",
        command="python3 /home/user/backup.py",
        schedule="daily",
        time="02:00"
    )
"""

__version__ = "1.0.0"
__author__ = "Operational Neural Network"

from .scheduler import CronScheduler, schedule_task, list_tasks, remove_task
from .exceptions import SchedulerError, ValidationError

__all__ = [
    'CronScheduler',
    'schedule_task',
    'list_tasks',
    'remove_task',
    'SchedulerError',
    'ValidationError'
]