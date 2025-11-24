from djitellopy import Tello
import vission as vision

tello = Tello()
tello.connect()
tello.streamon()

frame = tello.get_frame_read().frame
qr_data = vision.scan_frame(frame)

if not qr_data:
    tello.rotate_clockwise(20)  # search pattern
else:
    tello.move_forward(30)      # center and approach QR
    tello.land()