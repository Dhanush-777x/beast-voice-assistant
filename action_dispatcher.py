import logging
from typing import Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ActionDispatcher:
    def __init__(self):
        try:
            from executors.bspwm_executor import BspwmExecutor
            from executors.system_executor import SystemExecutor
            self.bspwm = BspwmExecutor()
            self.system = SystemExecutor()
        except ImportError:
            logger.warning("Could not import executors from 'executors' package, trying direct import")
            try:
                from bspwm_executor import BspwmExecutor
                from system_executor import SystemExecutor
                self.bspwm = BspwmExecutor()
                self.system = SystemExecutor()
            except ImportError:
                logger.error("Could not import executors")
                self.bspwm = None
                self.system = None
        
        from executors.browser_executor import BrowserExecutor
        self.browser = BrowserExecutor()
        
        self.handlers = {
            'switch_workspace': self._handle_switch_workspace,
            'move_window': self._handle_move_window,
            'open_app': self._handle_open_app,
            'open_url': self._handle_open_url,
            'youtube_search': self._handle_youtube_search,
            'youtube_open': self._handle_youtube_open,
            'youtube_pause': self._handle_youtube_pause,
            'scroll': self._handle_scroll,
            'type_text': self._handle_type_text,
            'press_key': self._handle_press_key,
        }
    
    def _handle_switch_workspace(self, number: int):
        if self.bspwm:
            self.bspwm.switch_workspace(number)
    
    def _handle_move_window(self, direction: str):
        if self.bspwm:
            self.bspwm.move_window(direction)
    
    def _handle_open_app(self, name: str):
        if self.system:
            self.system.open_app(name)
    
    def _handle_open_url(self, url: str):
        self.browser.open_url(url)
    
    def _handle_youtube_search(self, query: str):
        self.browser.youtube_search(query)
    
    def _handle_youtube_open(self):
        self.browser.youtube_open()
    
    def _handle_youtube_pause(self):
        self.browser.youtube_pause()
    
    def _handle_scroll(self, direction: str, amount: int = 3):
        if self.system:
            self.system.scroll(direction, amount)
    
    def _handle_type_text(self, text: str):
        if self.system:
            self.system.type_text(text)
    
    def _handle_press_key(self, key: str):
        if self.system:
            self.system.press_key(key)
    
    def dispatch(self, action_plan: Dict):
        actions = action_plan.get('actions', [])
        
        if not actions:
            logger.warning("No actions to execute")
            return
            
        logger.info(f"Executing {len(actions)} actions")
        
        for i, action in enumerate(actions):
            action_type = action.get('type')
            
            if not action_type:
                logger.error(f"Action {i} missing 'type' field")
                continue
                
            handler = self.handlers.get(action_type)
            
            if not handler:
                logger.error(f"Unknown action type: {action_type}")
                continue
                
            logger.info(f"Executing action {i+1}/{len(actions)}: {action_type}")
            
            try:
                params = {k: v for k, v in action.items() if k != 'type'}
                handler(**params)
            except Exception as e:
                logger.error(f"Failed to execute {action_type}: {e}")
                import traceback
                traceback.print_exc()
                
        logger.info("All actions completed")


if __name__ == "__main__":
    dispatcher = ActionDispatcher()
    
    test_plan = {
        "actions": [
            {"type": "youtube_search", "query": "relaxing music"}
        ]
    }
    
    dispatcher.dispatch(test_plan)
