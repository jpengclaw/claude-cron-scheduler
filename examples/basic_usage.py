"""
Basic example for Claude Cron Scheduler.

Schedule a simple daily task.
"""

from claude_cron_scheduler import CronScheduler


def main():
    """Schedule a basic daily task."""
    
    print("🚀 Scheduling daily backup task\n")
    
    scheduler = CronScheduler()
    
    # Schedule daily backup at 2 AM
    task = scheduler.schedule_task(
        name="daily-backup",
        command="python3 /home/user/backup.py",
        schedule="daily",
        time="02:00"
    )
    
    print(f"\n✅ Task scheduled!")
    print(f"   Name: {task.name}")
    print(f"   Schedule: {task.schedule}")
    print(f"   Command: {task.command}")


if __name__ == "__main__":
    main()