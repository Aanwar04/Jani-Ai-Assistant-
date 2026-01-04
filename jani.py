"""
JANI - Advanced Personal AI Assistant
Features: Voice Control, File Management, WhatsApp, Email, Web Automation, Smart GUI
"""

import speech_recognition as sr
import pyttsx3
import pyautogui
import time
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import threading
import queue
import logging
from openai import OpenAI
import webbrowser
import shutil
import re
from collections import defaultdict
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
from PIL import Image, ImageGrab

# ============ CONFIGURATION ============
class Config:
    def __init__(self):
        self.config_file = "jani_config.json"
        self.load_config()
    
    def load_config(self):
        default_config = {
            "openai_api_key": "YOUR_OPENAI_API_KEY_HERE",
            "wake_word": "hey jani",
            "voice_rate": 160,
            "voice_volume": 0.9,
            "voice_gender": "male",
            "contacts": {
                "sumit": {
                    "whatsapp": "Sumit Kumar",
                    "phone": "+911234567890",
                    "email": "sumit@example.com"
                },
                "boss": {
                    "whatsapp": "Manager",
                    "phone": "+919876543210",
                    "email": "boss@company.com"
                }
            },
            "apps": {
                "chrome": "Google Chrome",
                "vscode": "Visual Studio Code",
                "notepad": "Notepad",
                "excel": "Microsoft Excel",
                "word": "Microsoft Word"
            },
            "folders": {
                "downloads": str(Path.home() / "Downloads"),
                "documents": str(Path.home() / "Documents"),
                "desktop": str(Path.home() / "Desktop"),
                "work": str(Path.home() / "Documents" / "Work")
            },
            "file_categories": {
                "documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx"],
                "images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg"],
                "videos": [".mp4", ".avi", ".mkv", ".mov"],
                "audio": [".mp3", ".wav", ".flac"],
                "code": [".py", ".js", ".html", ".css", ".java", ".cpp"],
                "archives": [".zip", ".rar", ".7z", ".tar"]
            },
            "auto_organize": True,
            "screenshot_folder": str(Path.home() / "Pictures" / "Screenshots"),
            "pomodoro_work": 25,
            "pomodoro_break": 5
        }
        
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                data = json.load(f)
                default_config.update(data)
        else:
            self.save_config(default_config)
        
        self.__dict__.update(default_config)
    
    def save_config(self, data=None):
        if data is None:
            data = {k: v for k, v in self.__dict__.items() if k != 'config_file'}
        with open(self.config_file, 'w') as f:
            json.dump(data, f, indent=4)

# ============ LOGGING ============
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jani.log'),
        logging.StreamHandler()
    ]
)

# ============ VOICE ENGINE ============
class VoiceEngine:
    def __init__(self, config):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', config.voice_rate)
        self.engine.setProperty('volume', config.voice_volume)
        
        # Set voice gender
        voices = self.engine.getProperty('voices')
        if config.voice_gender == "female" and len(voices) > 1:
            self.engine.setProperty('voice', voices[1].id)
        elif len(voices) > 0:
            self.engine.setProperty('voice', voices[0].id)
        
        self.is_speaking = False
        self.speech_queue = queue.Queue()
        self.start_speech_thread()
    
    def start_speech_thread(self):
        def speech_worker():
            while True:
                text = self.speech_queue.get()
                if text is None:
                    break
                self._speak_now(text)
                self.speech_queue.task_done()
        
        thread = threading.Thread(target=speech_worker, daemon=True)
        thread.start()
    
    def _speak_now(self, text):
        logging.info(f"Speaking: {text}")
        self.is_speaking = True
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logging.error(f"Speech error: {e}")
        finally:
            self.is_speaking = False
    
    def speak(self, text):
        self.speech_queue.put(text)

# ============ SPEECH RECOGNITION ============
class SpeechRecognizer:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.energy_threshold = 4000
    
    def listen(self, timeout=5):
        try:
            with sr.Microphone() as source:
                logging.info("Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            command = self.recognizer.recognize_google(audio)
            logging.info(f"Heard: {command}")
            return command.lower()
        
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except Exception as e:
            logging.error(f"Speech recognition error: {e}")
            return "error"

# ============ AI BRAIN ============
class AIBrain:
    def __init__(self, config):
        self.config = config
        self.api_key = self.load_api_key()
        self.client = OpenAI(api_key=self.api_key)
    
    def load_api_key(self):
        """Load API key from secrets file or config"""
        # Try to load from secrets.env first
        try:
            if os.path.exists("secrets.env"):
                with open("secrets.env", "r") as f:
                    for line in f:
                        if line.startswith("OPENAI_API_KEY="):
                            return line.split("=", 1)[1].strip()
        except Exception as e:
            logging.warning(f"Could not load secrets file: {e}")
        
        # Fall back to config file
        return self.config.openai_api_key
    
    def interpret_command(self, command):
        system_prompt = f"""You are JANI, an advanced AI assistant. Convert voice commands to structured actions.

Available actions:
- send_whatsapp: Send message/file via WhatsApp
- send_email: Compose and send email
- open_app: Launch application
- search_web: Google search
- search_youtube: YouTube search
- take_screenshot: Capture screen (full, window, or region)
- organize_files: Sort files by type/date
- find_files: Search for files
- move_files: Move files between folders
- system_control: shutdown, restart, sleep, lock
- set_timer: Pomodoro or custom timer
- set_reminder: Create reminder
- read_emails: Check unread emails
- web_automate: Fill forms, extract data
- calculate: Math operations
- weather: Get weather info
- news: Latest news

Known contacts: {', '.join(self.config.contacts.keys())}
Known apps: {', '.join(self.config.apps.keys())}
Known folders: {', '.join(self.config.folders.keys())}

Response format (JSON only, no markdown):
{{
    "action": "action_name",
    "target": "target_value",
    "parameters": {{"key": "value"}},
    "confidence": 0.95,
    "clarification": "optional question if uncertain"
}}"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": command}
                ],
                temperature=0.2,
                max_tokens=200
            )
            
            result = response.choices[0].message.content.strip()
            
            # Remove markdown code blocks if present
            if result.startswith("```"):
                result = result.split("```")[1]
                if result.startswith("json"):
                    result = result[4:]
            
            result_json = json.loads(result.strip())
            logging.info(f"AI interpretation: {result_json}")
            return result_json
        
        except Exception as e:
            logging.error(f"AI error: {e}")
            return None

# ============ FILE MANAGER ============
class FileManager:
    def __init__(self, config):
        self.config = config
    
    def organize_folder(self, folder_path):
        """Organize files by category"""
        folder = Path(folder_path)
        if not folder.exists():
            return False, "Folder not found"
        
        organized_count = 0
        
        for file in folder.iterdir():
            if file.is_file():
                ext = file.suffix.lower()
                
                # Find category
                for category, extensions in self.config.file_categories.items():
                    if ext in extensions:
                        category_folder = folder / category.capitalize()
                        category_folder.mkdir(exist_ok=True)
                        
                        try:
                            shutil.move(str(file), str(category_folder / file.name))
                            organized_count += 1
                        except Exception as e:
                            logging.error(f"Move error: {e}")
        
        return True, f"Organized {organized_count} files"
    
    def find_files(self, folder_path, pattern=None, days_old=None):
        """Find files matching criteria"""
        folder = Path(folder_path)
        results = []
        
        for file in folder.rglob('*'):
            if file.is_file():
                match = True
                
                # Pattern matching
                if pattern and pattern.lower() not in file.name.lower():
                    match = False
                
                # Date filtering
                if days_old and match:
                    file_time = datetime.fromtimestamp(file.stat().st_mtime)
                    if datetime.now() - file_time > timedelta(days=days_old):
                        match = False
                
                if match:
                    results.append(str(file))
        
        return results
    
    def get_recent_files(self, folder_path, count=5):
        """Get most recently modified files"""
        folder = Path(folder_path)
        files = [(f, f.stat().st_mtime) for f in folder.iterdir() if f.is_file()]
        files.sort(key=lambda x: x[1], reverse=True)
        return [str(f[0]) for f in files[:count]]

# ============ EMAIL HANDLER ============
class EmailHandler:
    def __init__(self, config):
        self.config = config
        try:
            import win32com.client
            self.outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
        except:
            self.outlook = None
            logging.warning("Outlook not available")
    
    def read_unread_emails(self, count=5):
        """Read recent unread emails"""
        if not self.outlook:
            return []
        
        try:
            inbox = self.outlook.GetDefaultFolder(6)  # 6 = Inbox
            messages = inbox.Items
            messages.Sort("[ReceivedTime]", True)
            
            unread = []
            for msg in messages:
                if msg.UnRead and len(unread) < count:
                    unread.append({
                        "subject": msg.Subject,
                        "sender": msg.SenderName,
                        "received": str(msg.ReceivedTime),
                        "body": msg.Body[:200]
                    })
            
            return unread
        except Exception as e:
            logging.error(f"Email read error: {e}")
            return []
    
    def send_email(self, to_address, subject, body):
        """Send email via Outlook"""
        if not self.outlook:
            return False, "Outlook not available"
        
        try:
            mail = self.outlook.Application.CreateItem(0)
            mail.To = to_address
            mail.Subject = subject
            mail.Body = body
            mail.Send()
            return True, "Email sent"
        except Exception as e:
            logging.error(f"Email send error: {e}")
            return False, str(e)

# ============ ACTION EXECUTOR ============
class ActionExecutor:
    def __init__(self, config, voice):
        self.config = config
        self.voice = voice
        self.file_manager = FileManager(config)
        self.email_handler = EmailHandler(config)
        self.timers = {}
    
    def send_whatsapp(self, target, parameters=None):
        if target not in self.config.contacts:
            return False, f"Contact '{target}' not found"
        
        contact = self.config.contacts[target]
        phone = contact.get("phone", "").replace("+", "").replace(" ", "")
        
        if not phone:
            return False, "Phone number not configured"
        
        self.voice.speak(f"Opening WhatsApp for {target}")
        
        # Open WhatsApp Web
        url = f"https://web.whatsapp.com/send?phone={phone}"
        webbrowser.open(url)
        time.sleep(4)
        
        # Check if file needs to be sent
        if parameters and parameters.get("attach_file"):
            time.sleep(2)
            pyautogui.hotkey('ctrl', 'shift', 'o')
            time.sleep(1)
            
            # Get recent file or let user choose
            if parameters.get("recent"):
                recent = self.file_manager.get_recent_files(
                    self.config.folders["downloads"], 1
                )
                if recent:
                    pyautogui.write(recent[0])
                    pyautogui.press('enter')
        
        return True, f"WhatsApp opened for {target}"
    
    def send_email(self, target, parameters=None):
        if target not in self.config.contacts:
            return False, f"Contact '{target}' not found"
        
        email_addr = self.config.contacts[target].get("email")
        if not email_addr:
            return False, "Email not configured for contact"
        
        subject = parameters.get("subject", "Quick Message") if parameters else "Quick Message"
        body = parameters.get("body", "") if parameters else ""
        
        success, msg = self.email_handler.send_email(email_addr, subject, body)
        return success, msg
    
    def open_app(self, target):
        app_name = self.config.apps.get(target, target)
        self.voice.speak(f"Opening {app_name}")
        
        try:
            pyautogui.press('win')
            time.sleep(0.3)
            pyautogui.write(app_name)
            time.sleep(0.3)
            pyautogui.press('enter')
            return True, f"Opened {app_name}"
        except Exception as e:
            return False, str(e)
    
    def search_web(self, query):
        self.voice.speak(f"Searching for {query}")
        webbrowser.open(f"https://www.google.com/search?q={query}")
        return True, f"Searched: {query}"
    
    def search_youtube(self, query):
        self.voice.speak(f"Searching YouTube for {query}")
        webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        return True, f"YouTube search: {query}"
    
    def take_screenshot(self, parameters=None):
        mode = parameters.get("mode", "full") if parameters else "full"
        
        # Create screenshot folder
        screenshot_folder = Path(self.config.screenshot_folder)
        screenshot_folder.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = screenshot_folder / f"screenshot_{timestamp}.png"
        
        if mode == "full":
            screenshot = ImageGrab.grab()
        else:
            self.voice.speak("Select region with mouse")
            screenshot = ImageGrab.grab()
        
        screenshot.save(filename)
        self.voice.speak("Screenshot captured")
        return True, f"Saved: {filename.name}"
    
    def organize_files(self, target):
        folder_path = self.config.folders.get(target, target)
        self.voice.speak(f"Organizing {target} folder")
        
        success, msg = self.file_manager.organize_folder(folder_path)
        return success, msg
    
    def find_files(self, target, parameters=None):
        folder_path = self.config.folders.get(target, target)
        pattern = parameters.get("pattern") if parameters else None
        
        results = self.file_manager.find_files(folder_path, pattern)
        
        if results:
            return True, f"Found {len(results)} files"
        return False, "No files found"
    
    def system_control(self, target):
        self.voice.speak(f"Executing {target}")
        
        commands = {
            "shutdown": "shutdown /s /t 10",
            "restart": "shutdown /r /t 10",
            "sleep": "rundll32.exe powrprof.dll,SetSuspendState 0,1,0",
            "lock": lambda: pyautogui.hotkey('win', 'l')
        }
        
        if target in commands:
            cmd = commands[target]
            if callable(cmd):
                cmd()
            else:
                os.system(cmd)
            return True, f"{target.capitalize()} initiated"
        
        return False, "Unknown system command"
    
    def set_timer(self, parameters):
        duration = parameters.get("duration", 25) if parameters else 25
        timer_type = parameters.get("type", "work") if parameters else "work"
        
        self.voice.speak(f"Starting {duration} minute {timer_type} timer")
        
        def timer_callback():
            time.sleep(duration * 60)
            self.voice.speak(f"{timer_type} timer complete!")
        
        timer_thread = threading.Thread(target=timer_callback, daemon=True)
        timer_thread.start()
        
        return True, f"{duration}min timer started"
    
    def read_emails(self, parameters=None):
        count = parameters.get("count", 3) if parameters else 3
        emails = self.email_handler.read_unread_emails(count)
        
        if not emails:
            return False, "No unread emails"
        
        self.voice.speak(f"You have {len(emails)} unread emails")
        for email in emails:
            self.voice.speak(f"From {email['sender']}, subject: {email['subject']}")
        
        return True, f"{len(emails)} unread emails"
    
    def calculate(self, expression):
        try:
            # Safe eval for basic math
            allowed_chars = set("0123456789+-*/.()")
            if all(c in allowed_chars or c.isspace() for c in expression):
                result = eval(expression)
                self.voice.speak(f"The result is {result}")
                return True, str(result)
        except:
            pass
        return False, "Cannot calculate"
    
    def get_weather(self, location=None):
        # Open weather website
        if location:
            webbrowser.open(f"https://www.google.com/search?q=weather+{location}")
        else:
            webbrowser.open("https://www.google.com/search?q=weather")
        return True, "Weather information opened"

# ============ GUI ============
class JaniGUI:
    def __init__(self, assistant):
        self.assistant = assistant
        self.window = tk.Tk()
        self.window.title("JANI - AI Assistant")
        self.window.geometry("800x600")
        self.window.configure(bg="#1e1e1e")
        
        self.setup_ui()
    
    def setup_ui(self):
        # Header
        header = tk.Frame(self.window, bg="#2d2d2d", height=80)
        header.pack(fill=tk.X)
        
        title = tk.Label(header, text="🤖 JANI", font=("Arial", 24, "bold"),
                        bg="#2d2d2d", fg="#00ff00")
        title.pack(pady=20)
        
        # Status
        self.status_label = tk.Label(header, text="● Ready", font=("Arial", 12),
                                     bg="#2d2d2d", fg="#00ff00")
        self.status_label.pack()
        
        # Main container
        main = tk.Frame(self.window, bg="#1e1e1e")
        main.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left panel - Controls
        left = tk.Frame(main, bg="#2d2d2d", width=250)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        tk.Label(left, text="Quick Actions", font=("Arial", 14, "bold"),
                bg="#2d2d2d", fg="white").pack(pady=10)
        
        buttons = [
            ("🎤 Voice Command", self.voice_command),
            ("📱 Open WhatsApp", lambda: self.quick_action("whatsapp")),
            ("📧 Check Emails", lambda: self.quick_action("email")),
            ("📸 Screenshot", lambda: self.quick_action("screenshot")),
            ("📂 Organize Downloads", lambda: self.quick_action("organize")),
            ("🌐 Google Search", lambda: self.quick_action("search")),
            ("⚙️ Settings", self.open_settings)
        ]
        
        for text, command in buttons:
            btn = tk.Button(left, text=text, command=command,
                           bg="#3d3d3d", fg="white", font=("Arial", 10),
                           relief=tk.FLAT, padx=10, pady=8)
            btn.pack(fill=tk.X, pady=5, padx=10)
        
        # Right panel - Log
        right = tk.Frame(main, bg="#2d2d2d")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        tk.Label(right, text="Activity Log", font=("Arial", 14, "bold"),
                bg="#2d2d2d", fg="white").pack(pady=10)
        
        self.log_text = scrolledtext.ScrolledText(right, height=20,
                                                  bg="#1e1e1e", fg="#00ff00",
                                                  font=("Consolas", 10))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Command input
        input_frame = tk.Frame(self.window, bg="#2d2d2d")
        input_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        self.command_entry = tk.Entry(input_frame, font=("Arial", 12),
                                      bg="#3d3d3d", fg="white")
        self.command_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.command_entry.bind('<Return>', lambda e: self.execute_text_command())
        
        send_btn = tk.Button(input_frame, text="Send", command=self.execute_text_command,
                            bg="#00ff00", fg="black", font=("Arial", 12, "bold"))
        send_btn.pack(side=tk.RIGHT)
    
    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
    
    def voice_command(self):
        self.status_label.config(text="● Listening...", fg="#ffff00")
        self.log("Listening for voice command...")
        
        def listen_thread():
            command = self.assistant.speech.listen()
            if command:
                self.window.after(0, lambda: self.process_command(command))
            else:
                self.window.after(0, lambda: self.update_status("Ready", "#00ff00"))
        
        threading.Thread(target=listen_thread, daemon=True).start()
    
    def execute_text_command(self):
        command = self.command_entry.get()
        if command:
            self.command_entry.delete(0, tk.END)
            self.process_command(command)
    
    def process_command(self, command):
        self.log(f"Command: {command}")
        self.update_status("Processing...", "#ffff00")
        
        def process_thread():
            result = self.assistant.process_command_gui(command)
            self.window.after(0, lambda: self.log(f"Result: {result}"))
            self.window.after(0, lambda: self.update_status("Ready", "#00ff00"))
        
        threading.Thread(target=process_thread, daemon=True).start()
    
    def quick_action(self, action):
        actions = {
            "whatsapp": "open whatsapp web",
            "email": "read my emails",
            "screenshot": "take a screenshot",
            "organize": "organize downloads folder",
            "search": "search google"
        }
        if action in actions:
            self.process_command(actions[action])
    
    def open_settings(self):
        messagebox.showinfo("Settings", "Edit jani_config.json to customize settings")
    
    def update_status(self, text, color):
        self.status_label.config(text=f"● {text}", fg=color)
    
    def run(self):
        self.window.mainloop()

# ============ MAIN ASSISTANT ============
class JANI:
    def __init__(self):
        self.config = Config()
        self.voice = VoiceEngine(self.config)
        self.speech = SpeechRecognizer()
        self.brain = AIBrain(self.config)
        self.executor = ActionExecutor(self.config, self.voice)
        self.is_active = True
        self.gui_mode = False
    
    def process_command_gui(self, command):
        """Process command from GUI"""
        action_data = self.brain.interpret_command(command)
        
        if not action_data:
            return "Could not understand command"
        
        return self.execute_action(action_data)
    
    def execute_action(self, action_data):
        action = action_data.get("action")
        target = action_data.get("target")
        parameters = action_data.get("parameters", {})
        
        action_map = {
            "send_whatsapp": lambda: self.executor.send_whatsapp(target, parameters),
            "send_email": lambda: self.executor.send_email(target, parameters),
            "open_app": lambda: self.executor.open_app(target),
            "search_web": lambda: self.executor.search_web(target),
            "search_youtube": lambda: self.executor.search_youtube(target),
            "take_screenshot": lambda: self.executor.take_screenshot(parameters),
            "organize_files": lambda: self.executor.organize_files(target),
            "find_files": lambda: self.executor.find_files(target, parameters),
            "system_control": lambda: self.executor.system_control(target),
            "set_timer": lambda: self.executor.set_timer(parameters),
            "read_emails": lambda: self.executor.read_emails(parameters),
            "calculate": lambda: self.executor.calculate(target),
            "weather": lambda: self.executor.get_weather(target)
        }
        
        if action in action_map:
            success, message = action_map[action]()
            self.voice.speak(message)
            return message
        else:
            return "Action not supported yet"
    
    def run_voice_mode(self):
        """Run in voice-only mode"""
        self.voice.speak("Jani online. Waiting for wake word.")
        
        while self.is_active:
            command = self.speech.listen(timeout=3)
            
            if command and self.config.wake_word in command:
                self.voice.speak("Yes?")
                
                actual_command = self.speech.listen(timeout=5)
                if actual_command and actual_command != "error":
                    action_data = self.brain.interpret_command(actual_command)
                    if action_data:
                        self.execute_action(action_data)
    
    def run_gui_mode(self):
        """Run with GUI"""
        self.gui_mode = True
        gui = JaniGUI(self)
        self.voice.speak("Jani GUI initialized")
        gui.run()

# ============ MAIN ============
if __name__ == "__main__":
    print("=" * 60)
    print("         JANI - Advanced AI Personal Assistant")
    print("=" * 60)
    print("\nChoose mode:")
    print("1. GUI Mode (Recommended)")
    print("2. Voice Only Mode")
    print("3. Exit")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == "3":
        exit()
    
    jani = JANI()
    
    if choice == "1":
        jani.run_gui_mode()
    else:
        jani.run_voice_mode()