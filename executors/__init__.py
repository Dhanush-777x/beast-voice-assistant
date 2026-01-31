"""Executors package"""

from .bspwm_executor import BspwmExecutor
from .browser_executor import BrowserExecutor
from .system_executor import SystemExecutor

__all__ = ['BspwmExecutor', 'BrowserExecutor', 'SystemExecutor']
