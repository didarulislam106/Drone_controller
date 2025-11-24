import socket
import time
import cv2
import threading
from datetime import datetime

class Tello:
    def __init__(self, ip="192.168.10.1", port=8889, local_port=9000):
        self.tello_address = (ip, port)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("", local_port))
        self.sock.settimeout(5)
        print(f"[INFO] Socket bound to port {local_port}")
        
        # Video stream
        self.stream_on = False
        self.cap = None
        self.frame = None
        self.recording = False
        self.video_writer = None
        self.is_flying = False
        
        # RC control (for smoother movement)
        self.rc_active = False

    def send(self, command, delay=0.5, retry=1):
        """Send command with retry logic"""
        for attempt in range(retry + 1):
            print(f">>> {command} (attempt {attempt + 1}/{retry + 1})")
            try:
                self.sock.sendto(command.encode(), self.tello_address)
                response = self.sock.recv(1024).decode().strip()
                print(f"<<< {response}")
                
                if response == "ok":
                    time.sleep(delay)
                    return response
                elif response == "error":
                    print(f"[ERROR] Command failed: {command}")
                    if attempt < retry:
                        print("[INFO] Retrying...")
                        time.sleep(1)
                    else:
                        return response
                else:
                    time.sleep(delay)
                    return response
                    
            except socket.timeout:
                print(f"[WARNING] Timeout for: {command}")
                if attempt < retry:
                    print("[INFO] Retrying...")
                    time.sleep(1)
                else:
                    return None
            except Exception as e:
                print(f"[ERROR] Exception: {e}")
                return None
        
        return None

    def connect(self): 
        print("[INFO] Attempting to connect to Tello...")
        
        # Send command mode
        response = self.send("command", 1, retry=2)
        if response != "ok":
            print("[ERROR] Failed to enter command mode")
            return False
        
        print("[INFO] Command mode activated ✓")
        
        # Get battery level
        battery = self.send("battery?", 0.5, retry=1)
        if battery and battery not in ["error", None]:
            print(f"[INFO] Battery level: {battery}%")
        
        # Set speed to moderate
        self.send("speed 50", 0.5, retry=1)
        
        # Start video stream
        print("[INFO] Starting video stream...")
        stream_response = self.send("streamon", 1, retry=2)
        
        if stream_response == "ok":
            print("[INFO] Stream command accepted")
            time.sleep(2)
            self.start_video_stream()
        else:
            print("[WARNING] Stream command failed, but continuing...")
            time.sleep(1)
            self.start_video_stream()
        
        return True
    
    def start_video_stream(self):
        """Start receiving video stream from Tello"""
        self.stream_on = True
        
        def init_stream():
            try:
                print("[INFO] Initializing video capture...")
                # Try different methods to open stream
                self.cap = cv2.VideoCapture('udp://0.0.0.0:11111', cv2.CAP_FFMPEG)
                if not self.cap.isOpened():
                    self.cap = cv2.VideoCapture('udp://0.0.0.0:11111')
                
                if self.cap.isOpened():
                    # Set buffer size to 1 for lower latency
                    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    print("[INFO] Video stream started")
                    threading.Thread(target=self._update_frame, daemon=True).start()
                else:
                    print("[ERROR] Failed to open video stream")
            except Exception as e:
                print(f"[ERROR] Video stream error: {e}")
        
        threading.Thread(target=init_stream, daemon=True).start()
    
    def _update_frame(self):
        """Continuously update frame from video stream"""
        while self.stream_on:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    self.frame = frame
                    if self.recording and self.video_writer:
                        self.video_writer.write(frame)
            time.sleep(0.01)  # Reduced sleep for faster updates
    
    def get_frame(self):
        """Get current video frame"""
        return self.frame
    
    def take_photo(self):
        """Capture a photo and save it"""
        if self.frame is not None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"photo_{timestamp}.jpg"
            cv2.imwrite(filename, self.frame)
            print(f"[INFO] Photo saved: {filename}")
            return filename
        else:
            print("[WARNING] No frame available for photo")
        return None
    
    def start_recording(self):
        """Start recording video"""
        if self.frame is not None and not self.recording:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"video_{timestamp}.avi"
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            h, w = self.frame.shape[:2]
            self.video_writer = cv2.VideoWriter(filename, fourcc, 30.0, (w, h))
            self.recording = True
            print(f"[INFO] Recording started: {filename}")
            return filename
        return None
    
    def stop_recording(self):
        """Stop recording video"""
        if self.recording:
            self.recording = False
            if self.video_writer:
                self.video_writer.release()
                self.video_writer = None
            print("[INFO] Recording stopped")

    def takeoff(self):
        if self.is_flying:
            print("[WARNING] Already flying!")
            return
        print("[INFO] Initiating takeoff...")
        response = self.send("takeoff", 8, retry=2)  # Increased delay for takeoff
        if response == "ok":
            self.is_flying = True
            time.sleep(2)  # Wait for drone to stabilize
            print("[INFO] Takeoff successful ✓")
        else:
            print("[ERROR] Takeoff failed!")
    
    def land(self):
        if not self.is_flying:
            print("[WARNING] Not flying!")
            return
        print("[INFO] Initiating landing...")
        response = self.send("land", 8, retry=3)  # Increased retries for landing
        if response == "ok":
            self.is_flying = False
            print("[INFO] Landing successful ✓")
        else:
            print("[ERROR] Landing failed!")
            # Force land
            self.is_flying = False
    
    def emergency(self):
        print("[!!!] EMERGENCY STOP")
        self.send("emergency", 0.1, retry=0)
        self.is_flying = False

    # RC control for smoother movement
    def send_rc(self, lr, fb, ud, yaw):
        """
        Send RC control command
        lr: left/right (-100~100)
        fb: forward/backward (-100~100)
        ud: up/down (-100~100)
        yaw: yaw (-100~100)
        """
        command = f"rc {lr} {fb} {ud} {yaw}"
        try:
            self.sock.sendto(command.encode(), self.tello_address)
        except Exception as e:
            print(f"[ERROR] RC command failed: {e}")

    # Movement commands using duration
    def move_with_duration(self, lr=0, fb=0, ud=0, yaw=0, duration=1.0):
        """Move drone for a specific duration"""
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        
        print(f"[INFO] Moving: lr={lr}, fb={fb}, ud={ud}, yaw={yaw} for {duration}s")
        
        # Send RC command multiple times during duration
        steps = int(duration * 10)  # 10 times per second
        for _ in range(steps):
            self.send_rc(lr, fb, ud, yaw)
            time.sleep(0.1)
        
        # Stop movement
        self.send_rc(0, 0, 0, 0)
        time.sleep(0.2)

    # Updated movement methods
    def up(self, x=30):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        # Map distance to duration (approx 30cm = 1 second at speed 30)
        duration = x / 30.0
        self.move_with_duration(ud=30, duration=duration)
    
    def down(self, x=30):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        duration = x / 30.0
        self.move_with_duration(ud=-30, duration=duration)
    
    def left(self, x=50):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        duration = x / 50.0
        self.move_with_duration(lr=-40, duration=duration)
    
    def right(self, x=50):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        duration = x / 50.0
        self.move_with_duration(lr=40, duration=duration)
    
    def forward(self, x=50):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        duration = x / 50.0
        self.move_with_duration(fb=40, duration=duration)
    
    def back(self, x=50):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        duration = x / 50.0
        self.move_with_duration(fb=-40, duration=duration)

    # Rotation using RC
    def cw(self, deg=45):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        # Approximate rotation time (45 degrees ~= 0.5 seconds at yaw speed 50)
        duration = deg / 90.0
        self.move_with_duration(yaw=50, duration=duration)
    
    def ccw(self, deg=45):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        duration = deg / 90.0
        self.move_with_duration(yaw=-50, duration=duration)
    
    # Flips remain the same
    def flip_left(self):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        print("[INFO] Executing flip left...")
        # Ensure stable before flip
        self.send_rc(0, 0, 0, 0)
        time.sleep(0.5)
        response = self.send("flip l", 4, retry=1)
        if response == "ok":
            print("[INFO] Flip successful ✓")
        else:
            print("[WARNING] Flip may have failed")
    
    def flip_right(self):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        print("[INFO] Executing flip right...")
        self.send_rc(0, 0, 0, 0)
        time.sleep(0.5)
        response = self.send("flip r", 4, retry=1)
        if response == "ok":
            print("[INFO] Flip successful ✓")
        else:
            print("[WARNING] Flip may have failed")
    
    def flip_forward(self):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        self.send_rc(0, 0, 0, 0)
        time.sleep(0.5)
        self.send("flip f", 4, retry=1)
    
    def flip_back(self):
        if not self.is_flying:
            print("[WARNING] Not flying! Takeoff first.")
            return
        self.send_rc(0, 0, 0, 0)
        time.sleep(0.5)
        self.send("flip b", 4, retry=1)

    def close(self):
        print("[INFO] Closing connection...")
        
        # Stop any RC movement
        try:
            self.send_rc(0, 0, 0, 0)
        except:
            pass
        
        # Land if flying
        if self.is_flying:
            print("[INFO] Landing before disconnect...")
            self.land()
        
        self.stream_on = False
        if self.recording:
            self.stop_recording()
        if self.cap:
            self.cap.release()
        try:
            self.send("streamoff", 0.5)
        except:
            pass
        self.sock.close()
        print("[INFO] Connection closed")
