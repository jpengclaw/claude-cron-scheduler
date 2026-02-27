"""
Custom exceptions for Claude Cron Scheduler.
"""


class SchedulerError(Exception):
    """Raised when scheduler encounters an error."""
    
    def __init__(self, message: str = "Scheduler error"):
        self.message = message
        super().__init__(self.message)


class ValidationError(Exception):
    """Raised when input validation fails."""
    
    def __init__(self, message: str = "Validation error"):
        self.message = message
        super().__init__(self.message)


class TaskNotFoundError(Exception):
    """Raised when a task is not found."""
    
    def __init__(self, message: str = "Task not found"):
        self.message = message
        super().__init__(self.message)