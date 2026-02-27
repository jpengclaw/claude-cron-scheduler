"""
Cron expression parser and formatter.
"""

from typing import Optional, Tuple
from datetime import datetime, timedelta


def parse_cron_expression(expression: str) -> dict:
    """
    Parse a cron expression into components.
    
    Args:
        expression: Cron expression (e.g., "0 9 * * *")
        
    Returns:
        Dict with minute, hour, day, month, weekday
    """
    
    parts = expression.split()
    
    if len(parts) != 5:
        raise ValueError(f"Invalid cron expression: {expression}")
    
    return {
        'minute': parts[0],
        'hour': parts[1],
        'day': parts[2],
        'month': parts[3],
        'weekday': parts[4]
    }


def format_schedule(expression: str) -> str:
    """
    Format a cron expression into human-readable string.
    
    Args:
        expression: Cron expression
        
    Returns:
        Human-readable schedule string
    """
    
    parts = parse_cron_expression(expression)
    minute = parts['minute']
    hour = parts['hour']
    day = parts['day']
    month = parts['month']
    weekday = parts['weekday']
    
    # Common patterns
    if expression == "* * * * *":
        return "Every minute"
    
    if minute.startswith("*/"):
        interval = minute[2:]
        return f"Every {interval} minutes"
    
    if hour.startswith("*/"):
        interval = hour[2:]
        return f"Every {interval} hours"
    
    if minute == "0" and hour == "0" and day == "*" and month == "*" and weekday == "*":
        return "Daily at midnight"
    
    if minute == "0" and hour == "0" and day == "1" and month == "*" and weekday == "*":
        return "Monthly on the 1st"
    
    if minute == "0" and hour != "*" and day == "*" and month == "*" and weekday == "*":
        return f"Daily at {hour}:00"
    
    # Build time string
    time_str = ""
    if hour != "*" and minute != "*":
        time_str = f"at {hour}:{minute.zfill(2)}"
    
    # Build day string
    day_str = ""
    if weekday != "*":
        days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        if weekday.isdigit():
            day_str = f" on {days[int(weekday)]}"
        elif "," in weekday:
            day_nums = [int(d) for d in weekday.split(",")]
            day_str = f" on {', '.join([days[d] for d in day_nums])}"
        elif "-" in weekday:
            start, end = weekday.split("-")
            day_str = f" on {days[int(start)]}-{days[int(end)]}"
    
    if time_str or day_str:
        return f"Every {time_str}{day_str}".strip()
    
    return expression


def calculate_next_run(expression: str, from_time: Optional[datetime] = None) -> Optional[datetime]:
    """
    Calculate the next run time for a cron expression.
    
    Args:
        expression: Cron expression
        from_time: Start from this time (default: now)
        
    Returns:
        Next run datetime or None if not parseable
    """
    
    if from_time is None:
        from_time = datetime.now()
    
    parts = parse_cron_expression(expression)
    
    # Simple implementation for common cases
    minute = parts['minute']
    hour = parts['hour']
    
    # Every X minutes
    if minute.startswith("*/"):
        interval = int(minute[2:])
        current_minute = from_time.minute
        next_minute = ((current_minute // interval) + 1) * interval
        
        if next_minute >= 60:
            next_run = from_time.replace(minute=0, second=0) + timedelta(hours=1)
        else:
            next_run = from_time.replace(minute=next_minute, second=0)
        
        return next_run
    
    # Every hour
    if minute == "0" and hour == "*":
        next_hour = from_time.hour + 1
        if next_hour >= 24:
            next_run = from_time.replace(hour=0, minute=0, second=0) + timedelta(days=1)
        else:
            next_run = from_time.replace(hour=next_hour, minute=0, second=0)
        return next_run
    
    # Daily at specific time
    if hour != "*" and minute != "*":
        try:
            target_hour = int(hour) if hour.isdigit() else 0
            target_minute = int(minute) if minute.isdigit() else 0
            
            next_run = from_time.replace(hour=target_hour, minute=target_minute, second=0)
            
            if next_run <= from_time:
                next_run += timedelta(days=1)
            
            return next_run
        except (ValueError, IndexError):
            pass
    
    return None


def validate_cron_expression(expression: str) -> bool:
    """
    Validate a cron expression.
    
    Args:
        expression: Cron expression to validate
        
    Returns:
        True if valid
    """
    
    try:
        parts = parse_cron_expression(expression)
        
        # Validate ranges
        if parts['minute'] != '*':
            if not _validate_field(parts['minute'], 0, 59):
                return False
        
        if parts['hour'] != '*':
            if not _validate_field(parts['hour'], 0, 23):
                return False
        
        if parts['day'] != '*':
            if not _validate_field(parts['day'], 1, 31):
                return False
        
        if parts['month'] != '*':
            if not _validate_field(parts['month'], 1, 12):
                return False
        
        if parts['weekday'] != '*':
            if not _validate_field(parts['weekday'], 0, 7):
                return False
        
        return True
        
    except Exception:
        return False


def _validate_field(value: str, min_val: int, max_val: int) -> bool:
    """Validate a single cron field."""
    
    # Check for step values
    if '/' in value:
        base, step = value.split('/')
        if base != '*':
            if not _validate_field(base, min_val, max_val):
                return False
        try:
            step = int(step)
            return step > 0
        except ValueError:
            return False
    
    # Check for range
    if '-' in value:
        start, end = value.split('-')
        try:
            start = int(start)
            end = int(end)
            return min_val <= start <= max_val and min_val <= end <= max_val
        except ValueError:
            return False
    
    # Check for list
    if ',' in value:
        for v in value.split(','):
            if not _validate_field(v, min_val, max_val):
                return False
        return True
    
    # Check for single value
    if value.isdigit():
        return min_val <= int(value) <= max_val
    
    return value == '*'