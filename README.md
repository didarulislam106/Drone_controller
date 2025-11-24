# Tello Drone Controller 🚁

A Python-based GUI controller for DJI Tello drones with real-time video feed, keyboard controls, and flight management.

## Features

- **Real-time Video Feed**: Live camera stream from Tello drone (30 FPS)
- **GUI Controls**: Intuitive button-based interface for all flight operations
- **Keyboard Shortcuts**: Full keyboard control support for quick operations
- **Photo & Video Capture**: Take photos and record videos during flight
- **Flight Status Indicators**: Real-time visual feedback of drone state
- **Emergency Stop**: Quick emergency landing capability

## Requirements

### Hardware
- DJI Tello/Tello EDU drone
- Computer with WiFi capability

### Software
- Python 3.7+
- OpenCV (`cv2`)
- Tkinter (usually included with Python)
- Pillow (PIL)
- Tello SDK (`sdk.py` - included)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Drone_controller
   ```

2. **Install dependencies**
   ```bash
   pip install opencv-python pillow
   ```

3. **Connect to Tello**
   - Turn on the Tello drone
   - Connect your computer to the Tello WiFi network (TELLO-XXXXXX)

4. **Run the controller**
   ```bash
   python gui_controller.py
   ```

## Usage

### Connection
1. Launch the application
2. Click **CONNECT** button or ensure WiFi connection to Tello
3. Wait for connection confirmation (green status indicator)

### Flight Controls

#### GUI Buttons
- **TAKEOFF**: Launch the drone
- **LAND**: Land the drone safely
- **UP/DOWN/LEFT/RIGHT**: Directional movement
- **CW/CCW**: Rotate clockwise/counter-clockwise
- **FLIP LEFT/RIGHT**: Perform flip maneuvers
- **EMERGENCY STOP**: Immediate motor shutdown

#### Keyboard Shortcuts
| Key | Action |
|-----|--------|
| `Space` / `T` | Takeoff |
| `L` | Land |
| `Esc` / `E` | Emergency stop |
| `W` / `S` | Up / Down |
| `A` / `D` | Left / Right |
| `↑` / `↓` | Forward / Backward |
| `←` / `→` | Rotate Left / Right |
| `Q` | Rotate Counter-Clockwise |
| `Z` / `X` | Flip Left / Right |
| `P` | Take Photo |
| `R` | Toggle Recording |

### Camera Controls
- **PHOTO**: Capture single frame (saved as PNG)
- **RECORD**: Start/stop video recording (saved as AVI)

## Technical Details

### Architecture
- **GUI Framework**: Tkinter
- **Video Processing**: OpenCV (cv2)
- **Image Handling**: PIL/Pillow
- **Threading**: Multi-threaded for non-blocking UI
- **Communication**: UDP-based Tello SDK

### File Structure
```
Drone_controller/
├── gui_controller.py    # Main GUI application
├── sdk.py              # Tello SDK wrapper
├── photos/             # Captured photos (auto-created)
├── videos/             # Recorded videos (auto-created)
└── README.md           # This file
```

### Video Feed Specifications
- Resolution: 720x540 (scaled from Tello stream)
- Frame Rate: ~30 FPS
- Format: RGB colorspace
- Overlays: Recording indicator, flight status

## Safety Notes

⚠️ **Important Safety Guidelines**:
- Always fly in a safe, open environment
- Maintain visual line of sight
- Keep away from people and obstacles
- Emergency stop is available via `Esc` key
- Ensure sufficient battery before flight
- Follow local drone regulations

## Troubleshooting

### Connection Issues
- Verify WiFi connection to Tello network
- Restart the drone and application
- Check firewall settings (UDP ports 8889, 8890, 11111)

### Video Feed Problems
- Ensure drone is connected
- Check OpenCV installation: `pip install --upgrade opencv-python`
- Restart the application

### Control Lag
- Reduce WiFi interference
- Close other network-intensive applications
- Ensure computer is not in power-saving mode

## License

This project is for educational and personal use. Please respect DJI Tello SDK terms and local regulations.

## Contributing

Contributions are welcome! Please follow standard Python coding conventions and test thoroughly before submitting pull requests.

## Acknowledgments

- DJI Tello SDK
- Python Tkinter community
- OpenCV contributors
