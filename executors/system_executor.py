import subprocess
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SystemExecutor:
    def open_app(self, name: str):
        logger.info(f"Launching app: {name}")
        
        try:
            subprocess.Popen(
                [name],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            time.sleep(0.5)
        except Exception as e:
            logger.error(f"Failed to launch {name}: {e}")
            
    def scroll(self, direction: str, amount: int = 3):
        logger.info(f"Scrolling {direction} x{amount}")
        
        button = '4' if direction == 'up' else '5'
        
        try:
            for _ in range(amount):
                subprocess.run(
                    ['xdotool', 'click', button],
                    check=True
                )
                time.sleep(0.1)
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to scroll: {e}")
            
    def type_text(self, text: str):
        logger.info(f"Typing: {text[:50]}...")
        
        try:
            subprocess.run(
                ['xdotool', 'type', '--', text],
                check=True
            )
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to type text: {e}")
            
    def press_key(self, key: str):
        logger.info(f"Pressing key: {key}")
        
        try:
            subprocess.run(
                ['xdotool', 'key', key],
                check=True
            )
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to press key: {e}")


if __name__ == "__main__":
    system = SystemExecutor()
