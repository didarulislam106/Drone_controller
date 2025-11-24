import tkinter as tk
from tkinter import ttk
from sdk import Tello
import threading
import cv2
from PIL import Image, ImageTk

class TelloController:
    def __init__(self, master):
        self.master = master
        self.master.title("Tello Drone Controller 🚁")
        self.master.geometry("1200x700")
        self.master.configure(bg="#1a1a2e")
        self.master.resizable(False, False)

        self.tello = Tello()
        self.connected = False
        self.video_label = None
        self.updating_video = False
        self.connection_lock = threading.Lock()

        self.setup_ui()
        self.bind_keyboard()

    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.master, bg="#1a1a2e")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left panel - Video Feed
        left_panel = tk.Frame(main_frame, bg="#16213e", relief=tk.RIDGE, bd=3)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Video header
        video_header = tk.Frame(left_panel, bg="#0f3460", height=50)
        video_header.pack(fill=tk.X)
        tk.Label(video_header, text="📹 LIVE CAMERA FEED", font=("Arial", 16, "bold"), 
                bg="#0f3460", fg="#00d4ff").pack(pady=10)

        # Video display area
        self.video_frame = tk.Frame(left_panel, bg="#000000", width=720, height=540)
        self.video_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        self.video_frame.pack_propagate(False)

        self.video_label = tk.Label(self.video_frame, bg="#000000", 
                                     text="Camera Disconnected\n\n🎥\n\nConnect to Tello to view live feed",
                                     font=("Arial", 14), fg="#555555")
        self.video_label.pack(expand=True)

        # Camera controls under video
        camera_control_frame = tk.Frame(left_panel, bg="#16213e")
        camera_control_frame.pack(pady=10)

        self.photo_btn = self.create_styled_button(camera_control_frame, "📷 PHOTO", 
                                                    self.take_photo,
                                                    "#e94560", 0, 0)
        
        self.record_btn = self.create_styled_button(camera_control_frame, "⏺ RECORD", 
                                                     self.toggle_recording,
                                                     "#f07167", 0, 1)

        # Right panel - Controls
        right_panel = tk.Frame(main_frame, bg="#16213e", relief=tk.RIDGE, bd=3, width=420)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(0, 0))
        right_panel.pack_propagate(False)

        # Title
        title_frame = tk.Frame(right_panel, bg="#0f3460", height=60)
        title_frame.pack(fill=tk.X)
        tk.Label(title_frame, text="TELLO CONTROLLER", font=("Arial", 18, "bold"), 
                bg="#0f3460", fg="#00d4ff").pack(pady=15)

        # Connection section
        conn_frame = tk.Frame(right_panel, bg="#16213e")
        conn_frame.pack(pady=15)

        self.connect_btn = tk.Button(conn_frame, text="🔌 CONNECT", font=("Arial", 13, "bold"),
                                     bg="#00b894", fg="white", width=20, height=2,
                                     command=self.toggle_connection, relief=tk.FLAT,
                                     activebackground="#00cca3", cursor="hand2")
        self.connect_btn.pack()

        # Status indicator
        self.status_frame = tk.Frame(right_panel, bg="#2d4059", relief=tk.SUNKEN, bd=2)
        self.status_frame.pack(fill=tk.X, padx=20, pady=5)
        
        self.status_indicator = tk.Label(self.status_frame, text="●", font=("Arial", 20), 
                                         bg="#2d4059", fg="#ff4757")
        self.status_indicator.pack(side=tk.LEFT, padx=5)
        
        self.status = tk.Label(self.status_frame, text="Disconnected", font=("Arial", 11, "bold"),
                              bg="#2d4059", fg="#ffffff")
        self.status.pack(side=tk.LEFT, pady=8)
        
        # Flight status indicator
        self.flight_status = tk.Label(self.status_frame, text="", font=("Arial", 10, "bold"),
                                      bg="#2d4059", fg="#feca57")
        self.flight_status.pack(side=tk.RIGHT, padx=5)

        # Flight controls
        self.create_flight_controls(right_panel)

        # Bottom info
        info_frame = tk.Frame(right_panel, bg="#0f3460")
        info_frame.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Label(info_frame, text="⚠️ Ensure safe flying environment", 
                font=("Arial", 9), bg="#0f3460", fg="#feca57").pack(pady=5)

    def create_flight_controls(self, parent):
        control_frame = tk.Frame(parent, bg="#16213e")
        control_frame.pack(pady=10, padx=20)

        # Takeoff / Land section
        tk.Label(control_frame, text="⚡ PRIMARY CONTROLS", font=("Arial", 12, "bold"),
                bg="#16213e", fg="#00d4ff").grid(row=0, column=0, columnspan=4, pady=(0, 10))

        self.create_styled_button(control_frame, "🚀 TAKEOFF", self.takeoff, "#00b894", 1, 0, columnspan=2)
        self.create_styled_button(control_frame, "🛬 LAND", self.land, "#d63031", 1, 2, columnspan=2)

        # Movement controls
        tk.Label(control_frame, text="🎮 MOVEMENT", font=("Arial", 12, "bold"),
                bg="#16213e", fg="#00d4ff").grid(row=2, column=0, columnspan=4, pady=(15, 10))

        self.create_styled_button(control_frame, "⬆️ UP", self.up, "#4834d4", 3, 1)
        self.create_styled_button(control_frame, "⬅️ LEFT", self.left, "#4834d4", 4, 0)
        self.create_styled_button(control_frame, "⬇️ DOWN", self.down, "#4834d4", 5, 1)
        self.create_styled_button(control_frame, "➡️ RIGHT", self.right, "#4834d4", 4, 2)

        # Rotation controls
        self.create_styled_button(control_frame, "⟳ CW", self.rotate_cw, "#686de0", 4, 3)
        self.create_styled_button(control_frame, "⟲ CCW", self.rotate_ccw, "#686de0", 3, 3)

        # Flip controls
        tk.Label(control_frame, text="🔄 FLIPS", font=("Arial", 12, "bold"),
                bg="#16213e", fg="#00d4ff").grid(row=6, column=0, columnspan=4, pady=(15, 10))

        self.create_styled_button(control_frame, "⬅️ FLIP LEFT", self.flip_left, "#8e44ad", 7, 0, columnspan=2)
        self.create_styled_button(control_frame, "➡️ FLIP RIGHT", self.flip_right, "#8e44ad", 7, 2, columnspan=2)

        # Keyboard controls info
        keyboard_frame = tk.Frame(control_frame, bg="#1a1a2e", relief=tk.GROOVE, bd=2)
        keyboard_frame.grid(row=8, column=0, columnspan=4, pady=15, sticky="ew")
        
        tk.Label(keyboard_frame, text="⌨️ KEYBOARD SHORTCUTS", font=("Arial", 10, "bold"),
                bg="#1a1a2e", fg="#00d4ff").pack(pady=5)
        
        shortcuts_text = "Space: Takeoff | L: Land | E: Emergency\nW/S: Up/Down | A/D: Left/Right\nQ/E: Rotate | Z/X: Flip L/R\nArrow Keys: Forward/Back/Left/Right"
        tk.Label(keyboard_frame, text=shortcuts_text, font=("Arial", 8),
                bg="#1a1a2e", fg="#aaaaaa", justify=tk.LEFT).pack(pady=3)

        # Emergency button
        tk.Label(control_frame, text="🚨 EMERGENCY", font=("Arial", 12, "bold"),
                bg="#16213e", fg="#ff4757").grid(row=9, column=0, columnspan=4, pady=(15, 10))

        emergency_btn = tk.Button(control_frame, text="⚠️ EMERGENCY STOP", font=("Arial", 12, "bold"),
                                 bg="#ff4757", fg="white", width=28, height=2,
                                 command=lambda: threading.Thread(target=self.emergency, daemon=True).start(),
                                 relief=tk.FLAT, activebackground="#ff6b81", cursor="hand2")
        emergency_btn.grid(row=10, column=0, columnspan=4, pady=5)

    def create_styled_button(self, parent, text, command, color, row, col, columnspan=1):
        btn = tk.Button(parent, text=text, font=("Arial", 10, "bold"),
                       bg=color, fg="white", width=10, height=2,
                       command=lambda: threading.Thread(target=command, daemon=True).start(),
                       relief=tk.FLAT, activebackground=self.lighten_color(color),
                       cursor="hand2")
        btn.grid(row=row, column=col, columnspan=columnspan, padx=3, pady=3, sticky="ew")
        return btn

    def lighten_color(self, color):
        # Simple color lightening for hover effect
        colors = {
            "#00b894": "#00cca3", "#d63031": "#e74c3c", "#4834d4": "#6c5ce7",
            "#686de0": "#7d85f0", "#8e44ad": "#9b59b6", "#ff4757": "#ff6b81",
            "#e94560": "#ff6b81", "#f07167": "#ff8a80"
        }
        return colors.get(color, color)

    def toggle_connection(self):
        with self.connection_lock:
            if not self.connected:
                threading.Thread(target=self._connect_async, daemon=True).start()
            else:
                self._disconnect()

    def _connect_async(self):
        self.master.after(0, lambda: self.connect_btn.config(state=tk.DISABLED, text="⏳ Connecting..."))
        self.master.after(0, lambda: self.status.config(text="Connecting..."))
        
        try:
            success = self.tello.connect()
            if success:
                self.connected = True
                self.master.after(0, lambda: self.status.config(text="Connected ✓"))
                self.master.after(0, lambda: self.status_indicator.config(fg="#00ff00"))
                self.master.after(0, lambda: self.connect_btn.config(text="🔌 DISCONNECT", bg="#ff6b6b", state=tk.NORMAL))
                
                # Start video feed
                self.updating_video = True
                self.master.after(100, self.update_video_frame)
            else:
                raise Exception("Connection failed")
        except Exception as e:
            self.master.after(0, lambda: self.status.config(text="Connection Failed ✗"))
            self.master.after(0, lambda: self.connect_btn.config(state=tk.NORMAL, text="🔌 CONNECT"))
            print(f"[ERROR] Connection failed: {e}")

    def _disconnect(self):
        self.tello.close()
        self.connected = False
        self.updating_video = False
        self.status.config(text="Disconnected")
        self.status_indicator.config(fg="#ff4757")
        self.connect_btn.config(text="🔌 CONNECT", bg="#00b894")
        self.video_label.config(image="", text="Camera Disconnected\n\n🎥\n\nConnect to Tello to view live feed",
                               fg="#555555")

    def update_video_frame(self):
        if self.updating_video and self.connected:
            frame = self.tello.get_frame()
            if frame is not None:
                try:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    # Add recording indicator
                    if self.tello.recording:
                        cv2.circle(frame_rgb, (30, 30), 15, (255, 0, 0), -1)
                        cv2.putText(frame_rgb, "REC", (55, 40), cv2.FONT_HERSHEY_SIMPLEX, 
                                   0.7, (255, 0, 0), 2)
                    
                    # Add flight status overlay
                    if self.tello.is_flying:
                        cv2.putText(frame_rgb, "FLYING", (frame_rgb.shape[1] - 120, 40), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    img = Image.fromarray(frame_rgb)
                    img = img.resize((700, 525), Image.LANCZOS)
                    imgtk = ImageTk.PhotoImage(image=img)
                    self.video_label.imgtk = imgtk
                    self.video_label.configure(image=imgtk, text="")
                except Exception as e:
                    print(f"[ERROR] Frame update error: {e}")
            
            # Update flight status indicator
            if self.tello.is_flying:
                self.flight_status.config(text="✈️ FLYING")
            else:
                self.flight_status.config(text="")
            
            self.master.after(33, self.update_video_frame)  # ~30 FPS

    def bind_keyboard(self):
        """Bind keyboard controls"""
        # Takeoff and Landing
        self.master.bind('<space>', lambda e: self.keyboard_command(self.takeoff))
        self.master.bind('t', lambda e: self.keyboard_command(self.takeoff))
        self.master.bind('l', lambda e: self.keyboard_command(self.land))
        
        # Emergency
        self.master.bind('<Escape>', lambda e: self.keyboard_command(self.emergency))
        self.master.bind('e', lambda e: self.keyboard_command(self.emergency))
        
        # Movement - WASD
        self.master.bind('w', lambda e: self.keyboard_command(self.up))
        self.master.bind('s', lambda e: self.keyboard_command(self.down))
        self.master.bind('a', lambda e: self.keyboard_command(self.left))
        self.master.bind('d', lambda e: self.keyboard_command(self.right))
        
        # Arrow keys for forward/backward/left/right
        self.master.bind('<Up>', lambda e: self.keyboard_command(self.forward))
        self.master.bind('<Down>', lambda e: self.keyboard_command(self.back))
        self.master.bind('<Left>', lambda e: self.keyboard_command(self.left))
        self.master.bind('<Right>', lambda e: self.keyboard_command(self.right))
        
        # Rotation
        self.master.bind('q', lambda e: self.keyboard_command(self.rotate_ccw))
        self.master.bind('<Left>', lambda e: self.keyboard_command(self.rotate_ccw), add='+')
        self.master.bind('<Right>', lambda e: self.keyboard_command(self.rotate_cw), add='+')
        
        # Flips
        self.master.bind('z', lambda e: self.keyboard_command(self.flip_left))
        self.master.bind('x', lambda e: self.keyboard_command(self.flip_right))
        
        # Camera controls
        self.master.bind('p', lambda e: self.keyboard_command(self.take_photo))
        self.master.bind('r', lambda e: self.keyboard_command(self.toggle_recording))
        
        # Focus on window for keyboard input
        self.master.focus_set()
    
    def keyboard_command(self, command):
        """Execute command via keyboard with visual feedback"""
        if self.connected or command in [self.toggle_connection]:
            threading.Thread(target=command, daemon=True).start()
            # Visual feedback
            self.status.config(text="⌨️ Keyboard command sent")
            self.master.after(1000, lambda: self.status.config(text="Connected ✓") if self.connected else None)
        else:
            self.status.config(text="⚠️ Not connected!")
            self.master.after(1500, lambda: self.status.config(text="Disconnected"))

    # Drone control methods
    def takeoff(self): 
        if self.connected:
            self.tello.takeoff()
    
    def land(self): 
        if self.connected:
            self.tello.land()
    
    def emergency(self): 
        if self.connected:
            self.tello.emergency()
    
    def up(self): 
        if self.connected:
            self.tello.up()
    
    def down(self): 
        if self.connected:
            self.tello.down()
    
    def left(self): 
        if self.connected:
            self.tello.left()
    
    def right(self): 
        if self.connected:
            self.tello.right()
    
    def forward(self): 
        if self.connected:
            self.tello.forward()
    
    def back(self): 
        if self.connected:
            self.tello.back()
    
    def rotate_cw(self): 
        if self.connected:
            self.tello.cw(45)
    
    def rotate_ccw(self): 
        if self.connected:
            self.tello.ccw(45)
    
    def flip_left(self): 
        if self.connected:
            self.tello.flip_left()
    
    def flip_right(self): 
        if self.connected:
            self.tello.flip_right()
    
    def take_photo(self):
        if self.connected:
            filename = self.tello.take_photo()
            if filename:
                self.status.config(text=f"📷 Saved: {filename}")
                self.master.after(3000, lambda: self.status.config(text="Connected ✓") if self.connected else None)
        else:
            self.status.config(text="Not connected!")
    
    def toggle_recording(self):
        if not self.connected:
            self.status.config(text="Not connected!")
            return
            
        if not self.tello.recording:
            filename = self.tello.start_recording()
            if filename:
                self.record_btn.config(text="⏹ STOP", bg="#2ecc71")
                self.status.config(text="⏺ Recording...")
        else:
            self.tello.stop_recording()
            self.record_btn.config(text="⏺ RECORD", bg="#f07167")
            self.status.config(text="Connected ✓")
