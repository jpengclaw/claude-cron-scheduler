"""
Advanced example for Claude Cron Scheduler.

Schedule multiple tasks and manage them.
"""

from claude_cron_scheduler import CronScheduler, SchedulerError


def main():
    """Schedule multiple tasks and manage them."""
    
    print("🚀 Claude Cron Scheduler - Advanced Example\n")
    
    scheduler = CronScheduler()
    
    # Schedule various tasks
    tasks = [
        {
            "name": "hourly-health-check",
            "command": "python3 /home/user/health_check.py",
            "schedule": "every",
            "hours": 1
        },
        {
            "name": "daily-report",
            "command": "python3 /home/user/report.py",
            "schedule": "daily",
            "time": "08:00"
        },
        {
            "name": "weekly-cleanup",
            "command": "python3 /home/user/cleanup.py",
            "schedule": "weekly",
            "day": "sunday",
            "time": "03:00"
        }
    ]
    
    # Schedule all tasks
    print("📅 Scheduling tasks...\n")
    for task_config in tasks:
        try:
            task = scheduler.schedule_task(**task_config)
            print(f"  ✅ {task.name}: {task.schedule}")
        except SchedulerError as e:
            print(f"  ⚠️  {task_config['name']}: {e}")
    
    # List all tasks
    print("\n📋 Current tasks:")
    all_tasks = scheduler.list_tasks()
    for t in all_tasks:
        print(f"  - {t['name']}: {t['schedule']}")
    
    # Example: Get specific task
    print("\n🔍 Task details for 'daily-report':")
    task = scheduler.get_task("daily-report")
    if task:
        print(f"  Command: {task['command']}")
        print(f"  Schedule: {task['schedule']}")


if __name__ == "__main__":
    main()