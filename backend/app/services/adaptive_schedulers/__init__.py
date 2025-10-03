from .scheduler import Scheduler
from .sm18 import SM18Scheduler

__all__ = ["Scheduler", "SM18Scheduler"]


def create_scheduler() -> Scheduler:
    return SM18Scheduler()
