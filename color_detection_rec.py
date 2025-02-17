import sensor
import image
import time

# Define color thresholds
RED_THRESH = [(10, 40, 18 , 60, -15, 40)]
GREEN_THRESH = [(8, 36, -27, -4, -17, 21)]
YELLOW_THRESH = [(43 , 75, -11, 20, 2 , 48)]

# Initialize the camera sensor
sensor.reset()                     # Initialize the camera sensor
sensor.set_pixformat(sensor.RGB565) # Set pixel format to RGB565
sensor.set_framesize(sensor.QQVGA)   # Set frame size to QVGA (320x240)
sensor.skip_frames(time=2000)      # Let the camera adjust7
sensor.set_auto_gain(False)        # Disable automatic gain
sensor.set_auto_whitebal(False)    # Disable automatic white balance

while True:
    img = sensor.snapshot()        # Capture an image
    rects = img.find_rects(roi = ((50,10,60,70)))
    for r in rects:
        img.draw_rectangle((r.x(), r.y(), r.w(), r.h()) , color = (255 , 255 , 255) , thickness=2 , fill = False )

        roi = img.copy(roi = (r.x(), r.y(), r.w(), r.h()))

        red_blobs = roi.find_blobs(RED_THRESH, pixels_threshold=100)
        green_blobs = roi.find_blobs(GREEN_THRESH, pixels_threshold=100)
        yellow_blobs = roi.find_blobs(YELLOW_THRESH, pixels_threshold=100)

        # Check if there is any red blob within the rectangle
        if red_blobs:
            img.draw_rectangle(r.rect(), color=(255, 0, 0))  # Draw rectangle in red
            print("Red rectangle found at:", r.rect())

        if green_blobs:
            img.draw_rectangle(r.rect(), color= (0 , 255 , 0))
            print('green rectangle found at:' , r.rect())

        if yellow_blobs:
            img.draw_rectangle(r.rect(), color = (255 , 255 , 0))
            print('yellow rect found at:', r.rect())








