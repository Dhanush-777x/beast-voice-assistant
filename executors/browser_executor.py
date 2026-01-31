import logging
import time
import subprocess
import urllib.parse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BrowserExecutor:
    def __init__(self):
        self.browser_workspace = None
        self.browser_window_id = None
        
    def _find_browser_window(self):
        logger.info("Looking for Brave browser window...")
        
        try:
            window_classes = ['brave-browser', 'Brave-browser', 'brave', 'chromium']
            
            for wclass in window_classes:
                result = subprocess.run(
                    ['xdotool', 'search', '--class', wclass],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0 and result.stdout.strip():
                    window_ids = result.stdout.strip().split('\n')
                    if window_ids:
                        self.browser_window_id = window_ids[0]
                        logger.info(f"Found Brave window ID: {self.browser_window_id}")
                        self.browser_workspace = 2
                        return True
            
            logger.warning("Could not find Brave browser window")
            return False
            
        except Exception as e:
            logger.error(f"Error finding browser: {e}")
            return False
    
    def _get_screen_size(self):
        try:
            result = subprocess.run(
                ['xrandr', '--current'],
                capture_output=True,
                text=True
            )
            for line in result.stdout.split('\n'):
                if '*' in line and 'x' in line:
                    res = line.strip().split()[0]
                    w, h = res.split('x')
                    h = h.split('+')[0]
                    return int(w), int(h)
        except Exception as e:
            logger.error(f"Failed to get screen size: {e}")
        return 1920, 1080

    def _switch_to_browser_workspace(self):
        if self.browser_workspace is None:
            if not self._find_browser_window():
                self.browser_workspace = 2
        
        logger.info(f"Switching to workspace {self.browser_workspace}")
        try:
            subprocess.run(
                ['bspc', 'desktop', '-f', f'^{self.browser_workspace}'],
                check=True,
                capture_output=True
            )
            time.sleep(0.3)
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to switch workspace: {e}")
    
    def _focus_browser(self):
        logger.info("Focusing Brave browser")
        
        if self.browser_window_id is None:
            self._find_browser_window()
        
        try:
            if self.browser_window_id:
                subprocess.run(
                    ['xdotool', 'windowactivate', self.browser_window_id],
                    check=True
                )
                time.sleep(0.3)
                logger.info("Browser focused")
                return True
            
            window_classes = ['brave-browser', 'Brave-browser', 'brave']
            for wclass in window_classes:
                result = subprocess.run(
                    ['xdotool', 'search', '--class', wclass, 'windowactivate'],
                    capture_output=True
                )
                if result.returncode == 0:
                    logger.info(f"Browser focused (class: {wclass})")
                    time.sleep(0.3)
                    return True
            
            logger.warning("Could not focus browser")
            return False
            
        except Exception as e:
            logger.error(f"Failed to focus browser: {e}")
            return False
    
    def _pause_any_media(self):
        logger.info("Pausing any playing media...")
        try:
            result = subprocess.run(
                ['playerctl', 'pause'],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode == 0:
                logger.info("Media paused")
            
            time.sleep(0.3)
            
        except (FileNotFoundError, subprocess.TimeoutExpired):
            try:
                subprocess.run(['xdotool', 'key', 'XF86AudioPlay'], check=True)
                time.sleep(0.3)
            except:
                pass
        except Exception as e:
            logger.error(f"Failed to pause media: {e}")
    
    def _new_tab(self):
        try:
            subprocess.run(['xdotool', 'key', 'ctrl+t'], check=True)
            time.sleep(0.5)
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to open new tab: {e}")
    
    def _type_url(self, url: str):
        logger.info(f"Typing URL: {url}")
        try:
            subprocess.run(['xdotool', 'key', 'ctrl+l'], check=True)
            time.sleep(0.2)
            subprocess.run(['xdotool', 'type', '--clearmodifiers', '--', url], check=True)
            time.sleep(0.2)
            subprocess.run(['xdotool', 'key', 'Return'], check=True)
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to type URL: {e}")
    
    def open_url(self, url: str):
        logger.info(f"Opening URL: {url}")
        self._switch_to_browser_workspace()
        self._focus_browser()
        self._new_tab()
        self._type_url(url)
        time.sleep(1.5)
        logger.info("URL opened")
    
    def youtube_search(self, query: str):
        logger.info(f"YouTube search: '{query}'")
        
        self._pause_any_media()
        
        encoded_query = urllib.parse.quote_plus(query)
        search_url = f"https://www.youtube.com/results?search_query={encoded_query}"
        self.open_url(search_url)
        
        time.sleep(3.0)
        
        logger.info("Auto-clicking first video with mouse...")
        self._click_first_video()
        
        logger.info("YouTube search complete")
    
    def youtube_open(self):
        logger.info("Opening YouTube...")
        self._pause_any_media()
        self.open_url("https://www.youtube.com/")
        logger.info("YouTube opened")
    
    def _click_first_video(self):
        try:
            screen_w, screen_h = self._get_screen_size()
            logger.info(f"Screen size: {screen_w}x{screen_h}")

            subprocess.run(['xdotool', 'key', 'Home'], check=True)
            time.sleep(0.5)

            click_x = int(screen_w * 0.35)
            click_y = int(screen_h * 0.29)

            logger.info(f"Clicking first video at ({click_x}, {click_y})")

            subprocess.run(
                ['xdotool', 'mousemove', str(click_x), str(click_y)],
                check=True
            )
            time.sleep(0.2)

            subprocess.run(
                ['xdotool', 'click', '1'],
                check=True
            )
            time.sleep(1.0)

            logger.info("Mouse-clicked first video")

        except Exception as e:
            logger.error(f"Mouse click on first video failed: {e}")
            import traceback
            traceback.print_exc()
    
    def youtube_pause(self):
        logger.info("Toggling play/pause")
        
        try:
            result = subprocess.run(
                ['playerctl', 'play-pause'],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode == 0:
                logger.info("Toggled via playerctl")
                return
            
        except:
            pass
        
        try:
            subprocess.run(['xdotool', 'key', 'XF86AudioPlay'], check=True)
            logger.info("Toggled via media key")
            return
        except:
            pass
        
        try:
            self._switch_to_browser_workspace()
            self._focus_browser()
            subprocess.run(['xdotool', 'key', 'k'], check=True)
            logger.info("Toggled via YouTube 'k'")
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to pause: {e}")
    
    def close(self):
        pass
