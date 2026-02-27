"""
Claude Cron Scheduler - Core Module

Provides cron job scheduling for Claude Code. Enables creating system-based
cron jobs that run even when Claude isn't active.
"""

import subprocess
import re
import sys
from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass

from .exceptions import SchedulerError, ValidationError
from .parser import parse_cron_expression, format_schedule


@dataclass
class CronTask:
    """Represents a scheduled cron task."""
    name: str
    command: str
    schedule: str
    schedule_type: str  # cron, daily, weekly, monthly, every, at
    schedule_value: str  # The actual cron expression or time spec
    enabled: bool = True
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None


class CronScheduler:
    """
    Scheduler for creating and managing system cron jobs.
    
    Usage:
        scheduler = CronScheduler()
        scheduler.schedule_task(
            name="daily-backup",
            command="python3 /home/user/backup.py",
            schedule="daily",
            time="02:00"
        )
    """
    
    def __init__(self, log_directory: str = "~/.claude-cron/logs"):
        """
        Initialize the scheduler.
        
        Args:
            log_directory: Directory for task logs
        """
        self.log_directory = log_directory.replace("~", "/home/user")
        self._ensure_log_directory()
    
    def _ensure_log_directory(self):
        """Ensure log directory exists."""
        try:
            subprocess.run(
                ["mkdir", "-p", self.log_directory],
                capture_output=True
            )
        except Exception:
            pass
    
    def validate_name(self, name: str) -> bool:
        """Validate task name."""
        if not re.match(r'^[a-zA-Z0-9_-]+$', name):
            raise ValidationError(
                "Task name must be alphanumeric with hyphens/underscores only"
            )
        return True
    
    def validate_command(self, command: str) -> bool:
        """Validate command."""
        if not command or len(command.strip()) == 0:
            raise ValidationError("Command cannot be empty")
        return True
    
    def _generate_cron_expression(self, schedule_type: str, schedule_value: str) -> str:
        """Generate cron expression from schedule type and value."""
        
        if schedule_type == "cron":
            # Already a cron expression
            return schedule_value
        
        elif schedule_type == "at":
            # One-time: convert ISO time to cron
            try:
                dt = datetime.fromisoformat(schedule_value.replace('Z', '+00:00'))
                return f"{dt.minute} {dt.hour} {dt.day} {dt.month} *"
            except ValueError:
                raise ValidationError(
                    "Invalid at_time format. Use ISO 8601 (e.g., 2026-02-27T14:00:00Z)"
                )
        
        elif schedule_type == "every":
            # Every X minutes or hours
            if "minute" in schedule_value:
                minutes = int(schedule_value.split()[0])
                return f"*/{minutes} * * * *"
            elif "hour" in schedule_value:
                hours = int(schedule_value.split()[0])
                return f"0 */{hours} * * *"
            else:
                raise ValidationError("Invalid every schedule. Use 'X minute(s)' or 'X hour(s)'")
        
        elif schedule_type == "daily":
            # Daily at HH:MM
            parts = schedule_value.split(':')
            if len(parts) != 2:
                raise ValidationError("Time must be in HH:MM format")
            return f"{parts[1]} {parts[0]} * * *"
        
        elif schedule_type == "weekly":
            # Weekly on day at HH:MM
            parts = schedule_value.split()
            day_map = {
                'monday': 1, 'tuesday': 2, 'wednesday': 3, 'thursday': 4,
                'friday': 5, 'saturday': 6, 'sunday': 0, 'sun': 0, 'mon': 1
            }
            day = day_map.get(parts[0].lower())
            if day is None:
                raise ValidationError(f"Invalid day: {parts[0]}")
            time_parts = parts[1].split(':')
            return f"{time_parts[1]} {time_parts[0]} * * {day}"
        
        elif schedule_type == "monthly":
            # Monthly on date at HH:MM
            parts = schedule_value.split()
            date = int(parts[0])
            time_parts = parts[1].split(':')
            return f"{time_parts[1]} {time_parts[0]} {date} * *"
        
        else:
            raise ValidationError(f"Unknown schedule type: {schedule_type}")
    
    def schedule_task(
        self,
        name: str,
        command: str,
        schedule: str,
        schedule_value: Optional[str] = None,
        cron_expression: Optional[str] = None,
        at_time: Optional[str] = None,
        time: Optional[str] = None,
        day: Optional[str] = None,
        date: Optional[int] = None,
        minutes: Optional[int] = None,
        hours: Optional[int] = None,
        enabled: bool = True
    ) -> CronTask:
        """
        Schedule a new cron task.
        
        Args:
            name: Task name (unique identifier)
            command: Command to execute
            schedule: Schedule type (cron, at, every, daily, weekly, monthly)
            schedule_value: Combined schedule value (alternative to individual params)
            cron_expression: Custom cron expression (for schedule='cron')
            at_time: ISO timestamp (for schedule='at')
            time: Time in HH:MM (for daily/weekly/monthly)
            day: Day of week (for weekly)
            date: Day of month (for monthly)
            minutes: Every X minutes (for every)
            hours: Every X hours (for every)
            enabled: Whether task is enabled
            
        Returns:
            CronTask object
            
        Raises:
            ValidationError: If inputs are invalid
            SchedulerError: If scheduling fails
        """
        
        # Validate inputs
        self.validate_name(name)
        self.validate_command(command)
        
        # Build schedule value from parameters
        if not schedule_value:
            if schedule == "cron":
                schedule_value = cron_expression
            elif schedule == "at":
                schedule_value = at_time
            elif schedule == "every":
                if minutes:
                    schedule_value = f"{minutes} minute"
                elif hours:
                    schedule_value = f"{hours} hour"
                else:
                    raise ValidationError("Specify minutes or hours for 'every' schedule")
            elif schedule == "daily":
                schedule_value = time or "00:00"
            elif schedule == "weekly":
                if not day or not time:
                    raise ValidationError("Specify day and time for 'weekly' schedule")
                schedule_value = f"{day} {time}"
            elif schedule == "monthly":
                if not date or not time:
                    raise ValidationError("Specify date and time for 'monthly' schedule")
                schedule_value = f"{date} {time}"
        
        if not schedule_value:
            raise ValidationError("Could not determine schedule value")
        
        # Generate cron expression
        cron_expr = self._generate_cron_expression(schedule, schedule_value)
        
        # Add log redirection
        log_file = f"{self.log_directory}/{name}.log"
        full_command = f"{command} >> {log_file} 2>&1"
        
        # Create cron line
        cron_line = f"{cron_expr} {full_command}"
        
        # Add to crontab
        self._add_to_crontab(name, cron_line)
        
        # Return task info
        task = CronTask(
            name=name,
            command=command,
            schedule=format_schedule(cron_expr),
            schedule_type=schedule,
            schedule_value=schedule_value,
            enabled=enabled
        )
        
        print(f"✅ Task '{name}' scheduled: {format_schedule(cron_expr)}")
        return task
    
    def _add_to_crontab(self, name: str, cron_line: str):
        """Add a cron line to the user's crontab."""
        
        try:
            # Get current crontab
            result = subprocess.run(
                ["crontab", "-l"],
                capture_output=True,
                text=True
            )
            
            current_crontab = result.stdout if result.returncode == 0 else ""
            
            # Check if task exists
            task_marker = f"# Task: {name}"
            if task_marker in current_crontab:
                raise SchedulerError(
                    f"Task '{name}' already exists. Use update_task() to modify."
                )
            
            # Add new task with comment
            new_crontab = current_crontab + f"\n# Task: {name}\n{cron_line}\n"
            
            # Install new crontab
            process = subprocess.Popen(
                ["crontab", "-"],
                stdin=subprocess.PIPE,
                text=True
            )
            process.communicate(input=new_crontab)
            
            if process.returncode != 0:
                raise SchedulerError("Failed to install crontab")
                
        except SchedulerError:
            raise
        except Exception as e:
            raise SchedulerError(f"Error scheduling task: {e}")
    
    def list_tasks(self) -> List[Dict[str, Any]]:
        """
        List all scheduled tasks.
        
        Returns:
            List of task dictionaries
        """
        
        try:
            result = subprocess.run(
                ["crontab", "-l"],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                return []
            
            crontab = result.stdout
            tasks = []
            current_task = None
            
            for line in crontab.split('\n'):
                line = line.strip()
                
                if not line or (line.startswith('#') and 'Task:' not in line):
                    continue
                
                if 'Task:' in line:
                    task_name = line.split('Task:')[1].strip()
                    current_task = {'name': task_name}
                
                elif current_task and (line[0].isdigit() or line[0] == '*'):
                    parts = line.split()
                    if len(parts) >= 6:
                        cron_schedule = ' '.join(parts[:5])
                        command = ' '.join(parts[5:])
                        
                        current_task['schedule'] = format_schedule(cron_schedule)
                        current_task['command'] = command
                        current_task['cron_expression'] = cron_schedule
                        
                        tasks.append(current_task)
                        current_task = None
            
            return tasks
            
        except Exception as e:
            raise SchedulerError(f"Error listing tasks: {e}")
    
    def remove_task(self, name: str) -> bool:
        """
        Remove a scheduled task.
        
        Args:
            name: Task name to remove
            
        Returns:
            True if removed successfully
        """
        
        try:
            result = subprocess.run(
                ["crontab", "-l"],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                raise SchedulerError("No crontab found")
            
            current_crontab = result.stdout
            task_marker = f"# Task: {name}"
            
            if task_marker not in current_crontab:
                raise SchedulerError(f"Task '{name}' not found")
            
            # Remove task
            lines = current_crontab.split('\n')
            new_lines = []
            skip_next = False
            
            for line in lines:
                if skip_next:
                    skip_next = False
                    continue
                if task_marker in line:
                    skip_next = True
                    continue
                new_lines.append(line)
            
            new_crontab = '\n'.join(new_lines)
            
            process = subprocess.Popen(
                ["crontab", "-"],
                stdin=subprocess.PIPE,
                text=True
            )
            process.communicate(input=new_crontab)
            
            print(f"✅ Task '{name}' removed")
            return True
            
        except SchedulerError:
            raise
        except Exception as e:
            raise SchedulerError(f"Error removing task: {e}")
    
    def get_task(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Get details of a specific task.
        
        Args:
            name: Task name
            
        Returns:
            Task details dict or None
        """
        
        tasks = self.list_tasks()
        for task in tasks:
            if task['name'] == name:
                return task
        return None
    
    def update_task(
        self,
        name: str,
        new_command: Optional[str] = None,
        new_schedule: Optional[str] = None,
        new_time: Optional[str] = None
    ) -> bool:
        """
        Update an existing task.
        
        Args:
            name: Task name
            new_command: New command
            new_schedule: New schedule type
            new_time: New time
            
        Returns:
            True if updated successfully
        """
        
        # Remove and recreate
        task = self.get_task(name)
        if not task:
            raise SchedulerError(f"Task '{name}' not found")
        
        self.remove_task(name)
        
        # Rebuild with new params
        command = new_command or task['command']
        
        # For simplicity, reschedule as daily if no new schedule
        schedule = new_schedule or "daily"
        time_value = new_time or "00:00"
        
        self.schedule_task(
            name=name,
            command=command,
            schedule=schedule,
            time=time_value
        )
        
        return True


# Convenience functions

def schedule_task(name: str, command: str, **kwargs) -> CronTask:
    """Convenience function to schedule a task."""
    scheduler = CronScheduler()
    return scheduler.schedule_task(name, name, command, **kwargs)


def list_tasks() -> List[Dict[str, Any]]:
    """Convenience function to list tasks."""
    scheduler = CronScheduler()
    return scheduler.list_tasks()


def remove_task(name: str) -> bool:
    """Convenience function to remove a task."""
    scheduler = CronScheduler()
    return scheduler.remove_task(name)