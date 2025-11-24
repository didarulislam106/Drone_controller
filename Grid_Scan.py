from djitellopy import Tello
import time

tello = Tello()
tello.connect()
tello.takeoff()

# Example route: scan a 2m x 2m area
for i in range(2):
    tello.move_forward(100)  # move forward 1 meter
    tello.rotate_clockwise(90)
    tello.move_forward(100)
    tello.rotate_clockwise(90)

tello.land()