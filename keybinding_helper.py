import re
import logging
from typing import List, Dict, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KeybindingDatabase:
    def __init__(self, sxhkdrc_path: str = None):
        self.keybindings = []
        if sxhkdrc_path:
            self.load_from_file(sxhkdrc_path)
        else:
            self._init_default_keybindings()
    
    def _init_default_keybindings(self):
        self.keybindings = [
            {
                "keys": "ctrl + Return",
                "action": "Open Terminal (kitty)",
                "keywords": ["terminal", "kitty", "console", "shell"]
            },
            {
                "keys": "super + alt + Return",
                "action": "Open floating Terminal",
                "keywords": ["floating terminal", "floating"]
            },
            {
                "keys": "ctrl + space",
                "action": "Application menu",
                "keywords": ["menu", "launcher", "apps"]
            },
            {
                "keys": "super + w",
                "action": "Open Brave Browser",
                "keywords": ["browser", "brave", "web"]
            },
            {
                "keys": "super + e",
                "action": "Open Nautilus File Manager",
                "keywords": ["file manager", "nautilus", "files", "folders"]
            },
            {
                "keys": "shift + alt + p",
                "action": "Open Pavucontrol (sound control)",
                "keywords": ["sound", "audio", "volume control", "pavucontrol"]
            },
            {
                "keys": "ctrl + shift + m",
                "action": "(Super Productivity)",
                "keywords": ["super productivity", "todolist", "todo", "productivity"]
            },
            {
                "keys": "ctrl + alt + i",
                "action": "Spotify",
                "keywords": ["spotify", "music"]
            },
            {
                "keys": "super + shift + t",
                "action": "Theme Selector",
                "keywords": ["theme", "appearance", "style"]
            },
            {
                "keys": "super + alt + t",
                "action": "Terminal Selector",
                "keywords": ["terminal selector", "choose terminal"]
            },
            {
                "keys": "ctrl + super + alt + p",
                "action": "Power off",
                "keywords": ["power off", "shutdown"]
            },
            {
                "keys": "ctrl + super + alt + r",
                "action": "Reboot",
                "keywords": ["reboot", "restart"]
            },
            {
                "keys": "ctrl + super + alt + q",
                "action": "Log out",
                "keywords": ["logout", "quit"]
            },
            {
                "keys": "ctrl + super + alt + l",
                "action": "Lock screen",
                "keywords": ["lock", "lockscreen"]
            },
            {
                "keys": "ctrl + super + alt + k",
                "action": "Kill an app",
                "keywords": ["kill", "close app", "force quit"]
            },
            {
                "keys": "shift + alt + u",
                "action": "Hide Bar",
                "keywords": ["hide bar", "polybar"]
            },
            {
                "keys": "shift + alt + i",
                "action": "Unhide/Show Bar",
                "keywords": ["show bar", "unhide bar", "polybar"]
            },
            {
                "keys": "super + alt + w",
                "action": "Random wallpaper",
                "keywords": ["wallpaper", "background"]
            },
            {
                "keys": "super + alt + a",
                "action": "Mount Android phones",
                "keywords": ["android", "phone", "mount"]
            },
            {
                "keys": "super + alt + n",
                "action": "Network Manager (Wifi, Ethernet)",
                "keywords": ["network", "wifi", "ethernet"]
            },
            {
                "keys": "super + alt + m",
                "action": "Audio Mixer",
                "keywords": ["mixer", "audio mixer"]
            },
            {
                "keys": "alt + v",
                "action": "Clipboard manager",
                "keywords": ["clipboard", "copy", "paste history"]
            },
            {
                "keys": "super + shift + s",
                "action": "Screenshot",
                "keywords": ["screenshot", "capture", "screen"]
            },
            {
                "keys": "super + alt + b",
                "action": "Bluetooth",
                "keywords": ["bluetooth", "bt"]
            },
            {
                "keys": "super + BackSpace",
                "action": "Power Menu",
                "keywords": ["power menu", "shutdown menu"]
            },
            {
                "keys": "super + q",
                "action": "Close window",
                "keywords": ["close", "exit", "quit window"]
            },
            {
                "keys": "super + shift + q",
                "action": "Kill window",
                "keywords": ["kill window", "force close"]
            },
            {
                "keys": "super + 1",
                "action": "Switch to workspace 1",
                "keywords": ["workspace 1", "desktop 1"]
            },
            {
                "keys": "super + 2",
                "action": "Switch to workspace 2",
                "keywords": ["workspace 2", "desktop 2"]
            },
            {
                "keys": "super + 3",
                "action": "Switch to workspace 3",
                "keywords": ["workspace 3", "desktop 3"]
            },
            {
                "keys": "super + 4",
                "action": "Switch to workspace 4",
                "keywords": ["workspace 4", "desktop 4"]
            },
            {
                "keys": "super + 5",
                "action": "Switch to workspace 5",
                "keywords": ["workspace 5", "desktop 5"]
            },
            {
                "keys": "super + comma",
                "action": "Switch to previous workspace",
                "keywords": ["previous workspace", "prev workspace"]
            },
            {
                "keys": "super + period",
                "action": "Switch to next workspace",
                "keywords": ["next workspace"]
            },
            {
                "keys": "super + Left/h",
                "action": "Focus window to the left",
                "keywords": ["focus left", "window left"]
            },
            {
                "keys": "super + Down/j",
                "action": "Focus window below",
                "keywords": ["focus down", "window down"]
            },
            {
                "keys": "super + Up/k",
                "action": "Focus window above",
                "keywords": ["focus up", "window up"]
            },
            {
                "keys": "super + Right/l",
                "action": "Focus window to the right",
                "keywords": ["focus right", "window right"]
            },
            {
                "keys": "super + ctrl + Left/h",
                "action": "Swap window to the left",
                "keywords": ["swap left", "move window left"]
            },
            {
                "keys": "super + ctrl + Down/j",
                "action": "Swap window down",
                "keywords": ["swap down", "move window down"]
            },
            {
                "keys": "super + ctrl + Up/k",
                "action": "Swap window up",
                "keywords": ["swap up", "move window up"]
            },
            {
                "keys": "super + ctrl + Right/l",
                "action": "Swap window to the right",
                "keywords": ["swap right", "move window right"]
            },
        ]
    
    def load_from_file(self, filepath: str):
        pass
    
    def find_keybinding(self, query: str) -> Optional[List[Dict]]:
        query_lower = query.lower()
        matches = []
        
        is_web_media_request = any(word in query_lower for word in [
            'youtube', 'video', 'watch', 'search for', 'play on', 'on youtube'
        ])
        
        for kb in self.keybindings:
            if is_web_media_request:
                skip_actions = [
                    'Play/Pause media', 
                    'Next track', 
                    'Previous track',
                    'Open music player (ncmpcpp)',
                    'Scratchpad Spotify'
                ]
                if kb['action'] in skip_actions:
                    continue
            
            for keyword in kb["keywords"]:
                if keyword in query_lower:
                    matches.append(kb)
                    break
        
        return matches if matches else None


class KeybindingSuggester:
    def __init__(self):
        self.db = KeybindingDatabase()
        logger.info("Keybinding suggester initialized")
    
    def suggest(self, user_command: str) -> Optional[str]:
        matches = self.db.find_keybinding(user_command)
        
        if not matches:
            return None
        
        if len(matches) == 1:
            kb = matches[0]
            return f"Use keybinding: {kb['keys']}\n   Action: {kb['action']}"
        else:
            suggestions = ["Available keybindings:"]
            for i, kb in enumerate(matches[:5], 1):
                suggestions.append(f"   {i}. {kb['keys']} - {kb['action']}")
            return "\n".join(suggestions)


if __name__ == "__main__":
    suggester = KeybindingSuggester()
    
    test_queries = [
        "open terminal",
        "show me music controls",
        "how do I take a screenshot",
        "open file manager",
        "switch workspace",
        "lock screen"
    ]
    
    print("=== Keybinding Suggester Test ===\n")
    for query in test_queries:
        suggestion = suggester.suggest(query)
        print(f"Query: '{query}'")
        if suggestion:
            print(suggestion)
        else:
            print("   No keybinding found")
        print()
