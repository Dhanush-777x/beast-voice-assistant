import subprocess
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BspwmExecutor:
    def switch_workspace(self, number: int):
        logger.info(f"Switching to workspace {number}")
        
        try:
            subprocess.run(
                ['bspc', 'desktop', '-f', f'^{number}'],
                check=True,
                capture_output=True
            )
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to switch workspace: {e}")
            
    def move_window(self, direction: str):
        logger.info(f"Moving window {direction}")
        
        try:
            subprocess.run(
                ['bspc', 'node', '-s', direction],
                check=True,
                capture_output=True
            )
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to move window: {e}")


if __name__ == "__main__":
    bspwm = BspwmExecutor()
    bspwm.switch_workspace(2)
