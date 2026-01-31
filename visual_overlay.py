"""Visual overlay for voice assistant - Glassmorphism with glossy effect"""

import tkinter as tk
from tkinter import font as tkfont
import threading
import queue
import math
import time

class VoiceAssistantOverlay:
    """
    Minimal floating overlay with glassmorphism:
    - 6 dots jumping when listening (#b4befe color)
    - Text appears in same space when not listening
    - Glossy glass effect
    """
    
    def __init__(self):
        self.root = tk.Tk(className="VoiceAssistantOverlay")
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)

        # Start hidden
        self.root.withdraw()
        self.root.attributes('-alpha', 0.92)  # Slightly transparent for glass effect
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Compact window
        window_width = 300
        window_height = 150
        x = (screen_width - window_width) // 2
        y = screen_height - window_height - 50
        
        self.root.geometry(f'{window_width}x{window_height}+{x}+{y}')
        
        # Glassmorphism background
        self.root.configure(bg='#1e1e2e')
       
        # Single glass frame (no border)
        inner_frame = tk.Frame(
            self.root,
            bg='#1e1e2e'
        )
        inner_frame.pack(fill='both', expand=True)

        # Add subtle top highlight for glossy effect
        highlight = tk.Frame(
            inner_frame,
            bg='#2d2d3f',
            height=1
        )
        highlight.pack(fill='x')
        
        # Single canvas for both dots AND text
        self.canvas = tk.Canvas(
            inner_frame,
            width=window_width - 4,
            height=70,
            bg='#1e1e2e',
            highlightthickness=0
        )
        self.canvas.pack(pady=8)
        
        # Status label at bottom with more space
        status_font = tkfont.Font(family="SF Pro Display", size=8, weight="normal")
        self.status_label = tk.Label(
            inner_frame,
            text="",
            font=status_font,
            fg='#b4befe',
            bg='#1e1e2e'
        )
        self.status_label.pack(pady=10)  # More padding at bottom
        
        # Animation state
        self.is_listening = False
        self.is_visible = False
        self.time = 0
        self.current_text = ""
        
        # Dots parameters
        self.num_dots = 6
        self.dot_radius = 5
        self.dot_spacing = 18
        
        # Command queue
        self.command_queue = queue.Queue()
        
        # Start animation loop
        self.animate()
        
    def draw_content(self):
        """Draw either dots (listening) or text (not listening)"""
        self.canvas.delete('all')
        
        if not self.is_visible:
            return
        
        canvas_width = 276
        canvas_height = 70
        
        if self.is_listening:
            # Draw jumping dots
            self.draw_jumping_dots(canvas_width, canvas_height)
        else:
            # Draw text in center
            if self.current_text:
                self.draw_centered_text(canvas_width, canvas_height)
    
    def draw_jumping_dots(self, canvas_width, canvas_height):
        """Draw 6 glossy dots jumping one by one"""
        # Center the dots
        total_width = (self.num_dots - 1) * self.dot_spacing
        start_x = (canvas_width - total_width) / 2
        base_y = canvas_height / 2
        
        # Slower time progression
        self.time += 0.04
        
        for i in range(self.num_dots):
            x = start_x + i * self.dot_spacing
            
            # Each dot jumps with offset timing
            offset = i * 0.8
            jump_height = 12 * abs(math.sin(self.time + offset))
            y = base_y - jump_height
            
            # Draw glossy effect (shadow + main dot + highlight)
            
            # Shadow (slightly below and darker)
            shadow_color = '#7a7aaf'
            self.canvas.create_oval(
                x - self.dot_radius, y - self.dot_radius + 1,
                x + self.dot_radius, y + self.dot_radius + 1,
                fill=shadow_color,
                outline=''
            )
            
            # Main dot - #b4befe color
            dot_color = '#b4befe'
            self.canvas.create_oval(
                x - self.dot_radius, y - self.dot_radius,
                x + self.dot_radius, y + self.dot_radius,
                fill=dot_color,
                outline=''
            )
            
            # Glossy highlight (small lighter circle on top-left)
            highlight_color = '#dcdeff'
            highlight_offset = 1.5
            self.canvas.create_oval(
                x - 2 - highlight_offset, y - 2 - highlight_offset,
                x + 1 - highlight_offset, y + 1 - highlight_offset,
                fill=highlight_color,
                outline=''
            )
    
    def draw_centered_text(self, canvas_width, canvas_height):
        """Draw text in center of canvas"""
        center_x = canvas_width / 2
        center_y = canvas_height / 2
        
        # Draw text with wrapping
        self.canvas.create_text(
            center_x, center_y,
            text=self.current_text,
            fill='#cdd6f4',  # Slightly softer white
            font=('SF Pro Display', 11),
            width=260,
            justify='center'
        )
    
    def animate(self):
        """Animation loop"""
        if self.is_visible:
            self.draw_content()
        
        self.root.after(16, self.animate)  # 60 FPS
    
    def start_listening(self):
        """Show listening animation"""
        self.is_listening = True
        self.is_visible = True
        self.time = 0
        self.current_text = ""
        self.root.deiconify()
        self.root.attributes('-alpha', 0.92)
        self.status_label.config(text="Listening...", fg='#b4befe')
        
    def stop_listening(self):
        """Stop listening animation"""
        self.is_listening = False
        self.status_label.config(text="Processing...", fg='#a6adc8')
        
    def show_transcription(self, text: str):
        """Display transcribed text in center"""
        self.is_visible = True
        self.is_listening = False
        self.current_text = f'"{text}"'
        self.root.attributes('-alpha', 0.92)
        self.status_label.config(text="Executing...", fg='#b4befe')
        
    def show_result(self, message: str):
        """Show execution result"""
        self.is_visible = True
        self.status_label.config(text=message, fg='#a6e3a1')  # Green
        # Auto-hide after 2 seconds
        self.root.after(2000, self.hide)
        
    def show_error(self, error: str):
        """Show error message"""
        self.is_visible = True
        self.current_text = ""
        self.status_label.config(text=f"Error: {error}", fg='#f38ba8')  # Red
        self.root.after(3000, self.hide)
        
    def hide(self):
        """Hide the overlay"""
        self.is_visible = False
        self.is_listening = False
        self.current_text = ""
        self.root.withdraw()
        self.canvas.delete('all')
        self.status_label.config(text="")
        
    def process_commands(self):
        """Process commands from queue"""
        try:
            while True:
                cmd, data = self.command_queue.get_nowait()
                
                if cmd == 'start_listening':
                    self.start_listening()
                elif cmd == 'stop_listening':
                    self.stop_listening()
                elif cmd == 'show_transcription':
                    self.show_transcription(data)
                elif cmd == 'show_result':
                    self.show_result(data)
                elif cmd == 'show_error':
                    self.show_error(data)
                elif cmd == 'hide':
                    self.hide()
                    
        except queue.Empty:
            pass
        finally:
            self.root.after(50, self.process_commands)
    
    def run(self):
        """Start the overlay"""
        self.process_commands()
        self.root.mainloop()
    
    def get_command_queue(self):
        """Get command queue"""
        return self.command_queue


class OverlayController:
    """Non-blocking controller for the overlay"""
    
    def __init__(self):
        self.overlay = None
        self.command_queue = None
        self.thread = None
        
    def start(self):
        """Start overlay in separate thread"""
        self.thread = threading.Thread(target=self._run_overlay, daemon=True)
        self.thread.start()
        time.sleep(0.5)
        
    def _run_overlay(self):
        """Run overlay in thread"""
        self.overlay = VoiceAssistantOverlay()
        self.command_queue = self.overlay.get_command_queue()
        self.overlay.run()
    
    def start_listening(self):
        if self.command_queue:
            self.command_queue.put(('start_listening', None))
    
    def stop_listening(self):
        if self.command_queue:
            self.command_queue.put(('stop_listening', None))
    
    def show_transcription(self, text: str):
        if self.command_queue:
            self.command_queue.put(('show_transcription', text))
    
    def show_result(self, message: str):
        if self.command_queue:
            self.command_queue.put(('show_result', message))
    
    def show_error(self, error: str):
        if self.command_queue:
            self.command_queue.put(('show_error', error))
    
    def hide(self):
        if self.command_queue:
            self.command_queue.put(('hide', None))


if __name__ == "__main__":
    import time
    
    controller = OverlayController()
    controller.start()
    
    print("Testing glassmorphism overlay...")
    time.sleep(2)
    
    print("\n1. Start listening (glossy dots jump)")
    controller.start_listening()
    time.sleep(5)
    
    print("2. Show transcription")
    controller.stop_listening()
    controller.show_transcription("Play some relaxing lofi hip hop music on YouTube")
    time.sleep(3)
    
    print("3. Show result")
    controller.show_result("✓ Done")
    time.sleep(3)
    
    print("\n4. Another cycle")
    controller.start_listening()
    time.sleep(3)
    controller.stop_listening()
    controller.show_transcription("Open Firefox and search for the weather")
    time.sleep(3)
    controller.show_result("✓ Done")
    time.sleep(3)
    
    print("\nTest complete")
