import sensor, time , image , math, utime , time, pyb
from ulab import numpy as np
from pyb import LED
from machine import Pin

RED , GREEN , YELLOW , WHITE= 0,1,2,3

green_led = pyb.LED(2)
Red_led = pyb.LED(1)
Blue_led = pyb.LED(3)

#MUST BE CHANGED///////////////////////////////////////////////////////
PIN3 = Pin('P8', Pin.OUT_PP)
PIN4 = Pin('P9', Pin.OUT_PP)
PIN1 = Pin('P7', Pin.OUT_PP)


RED_THRESH = [(10, 40, 18 , 60, -15, 40)]
GREEN_THRESH = [(8, 36, -27, -4, -17, 21)]
YELLOW_THRESH = [(60 , 80, -11, 20, 10 , 48)]

WHITE_THRESH = [(200 , 255)]

timer1, counter = 0, 0

class style():
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    UNDERLINE = '\033[4m'
    RESET = '\033[0m'


patterns = {
    'H': [
        np.array([[1, 0, 1],
                  [1, 1, 1],
                  [1, 0, 1]]),

        np.array([[1, 1, 1],
                  [0, 1, 0],
                  [1, 1, 1]])
    ],

    'S': [

        np.array([[1, 1, 1],
                  [1, 1, 1],
                  [1, 1, 1]]),

        np.array([[1, 1, 1],
                  [1, 1, 0],
                  [1, 1, 1]]),

        np.array([[1, 1, 1],
                  [1, 1, 1],
                  [1, 1, 0]]),

        np.array([[0, 1, 1],
                  [1, 1, 1],
                  [1, 1, 1]])
    ],

    'U': [
        np.array([[1, 0, 1],
                  [1, 0, 1],
                  [1, 1, 1]]),

        np.array([[1, 1, 1],
                  [1, 0, 1],
                  [1, 0, 1]]),

        np.array([[1, 1, 1],
                  [0, 0, 1],
                  [1, 1, 1]]),

        np.array([[1, 1, 1],
                  [1, 0, 0],
                  [1, 1, 1]])
    ]
}

sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QQVGA)
sensor.set_auto_gain(False)
sensor.set_auto_whitebal(False)
sensor.skip_frames(time=2000)
clock = time.clock()

def AreaConditions(blob):
    return (
        blob.area() >= 200 and
        10 <= blob.w() <= 80 and
        0.1 <= blob.pixels() / blob.area() <= 0.8 and
        0.5 <= blob.w() / blob.h() <= 2 and
        0.5 <= blob.h() / blob.w() <= 2
    )


def LittleAreaConditions(blob):
    return (
        blob.area() >= 300 and
        0.5 <= blob.w() / blob.h() <= 2 and
        0.5 <= blob.h() / blob.w() <= 2 and
        blob.area() >= 100
)


def ColorBlobsConditions(blob):
    pass
#     width = blob.w()
#     height = blob.h()
#     blob_area = blob.w() * blob.h()

#     return(
#     0.75 <= width / (height + 10**-6) <= 1.5 and
#     300 < blob_area < 5000
#     )

def filterblb(B):
    return (20 < B.x() < 140 and
            10 < B.y() < 100 )
def reset():
    PIN1.high()
    PIN3.high()
    PIN4.high()

def FoundVictim(letter):
    global timer1, counter
    timer = pyb.millis()
    if timer - timer1 <= 2000 or counter == 0:
        print(timer - timer1,counter)
        if letter == 'U' or letter == 'green': #11
            PIN3.low()
            PIN4.low()
            print(PIN3.value(), PIN4.value())
            # time.sleep(1)
            if counter == 0:
                timer1 = pyb.millis()
                counter = 1

        elif letter == 'H' or letter == 'red': #10
            PIN3.high()
            PIN4.low()
            print(PIN3.value(), PIN4.value())
            # time.sleep(1)
            if counter == 0:
                timer1 = pyb.millis()
                counter = 1

        elif letter == 'S' or letter == 'yellow': #01
            PIN3.low()
            PIN4.high()
            print(PIN3.value(), PIN4.value())
            # time.sleep(1)
            if counter == 0:
                timer1 = pyb.millis()
                counter = 1
    else:
        print(timer - timer1,counter)
        if counter == 1:
            reset()
            counter = 0
            print(style.BLUE , 'finisheddddddd', style.RESET)





# C1 (x, y)         C2 (x + w, y)
# +------------------+
# |                  |
# |                  |
# |                  |
# |                  |
# +------------------+
# C4 (x, y + h)     C3 (x + w, y + h)

# def angle_between(v1, v2):
#     return abs(math.degrees(math.atan2(v2[1], v2[0]) - math.atan2(v1[1], v1[0])))

# def CheckRect(r):

#     corners =   [(r.x(), r.y()), #C1
#                 (r.x() + r.w() , r.y()), #C2
#                 (r.x() + r.w() , r.y() + r.h()), #C3
#                 (r.x() , r.y() + r.h()) # C4
#                 ]

#     v1 = (corners[1][0] - corners[0][0], 0)  # Top edge
#     v2 = (corners[2][0] - corners[1][0], corners[2][1] - corners[1][1])  # Right edge
#     v3 = (corners[3][0] - corners[2][0], 0)  # Bottom edge
#     v4 = (0, corners[0][1] - corners[3][1])  #left edge

#     angles = [angle_between(v1, v4),
#               angle_between(v1, v2),
#               angle_between(v2, v3)]

#     print(angles)
#     return all(abs(angle - 90) < 10 for angle in angles)



while True:
    clock.tick()
    img = sensor.snapshot()
    red_blobs , green_blobs , yellow_blobs = [], [], []

    rects = img.find_rects()
    for r in rects:
        if ColorBlobsConditions(r):
            # img.draw_rectangle((r.x(), r.y(), r.w(), r.h()) , color = (255 , 255 , 255) , thickness=2 , fill = False )
            try:
                roi = img.copy(roi = (r.x(), r.y(), r.w(), r.h()))
            except Exception:
                pass

            red_blobs = roi.find_blobs(RED_THRESH, pixels_threshold=100)
            green_blobs = roi.find_blobs(GREEN_THRESH, pixels_threshold=100)
            yellow_blobs = roi.find_blobs(YELLOW_THRESH, pixels_threshold=100)

            # Check if there is any red blob within the rectangle



    if len(red_blobs) != 0 or len(green_blobs) != 0 or len(yellow_blobs) != 0:
        if red_blobs:
            img.draw_rectangle(r.rect(), color=(255, 0, 0))  # Draw rectangle in red
            print("Red rectangle found at:", r.rect())
            FoundVictim('R')

        if green_blobs:
            img.draw_rectangle(r.rect(), color= (0 , 255 , 0))
            print('green rectangle found at:' , r.rect())
            FoundVictim('G')

        if yellow_blobs:
            img.draw_rectangle(r.rect(), color = (255 , 255 , 0))
            print('yellow rect found at:', r.rect())
            FoundVictim('Y')


    else:
        lines = []

        img.to_grayscale()
        img.gaussian(2)
        img.mean(8 , threshold=True , offset=20 , invert=True)
        img.binary([(0,100)],invert = True)
        img.lens_corr(strenght = 1.8)

        vic_blb = img.find_blobs([(200,255)] , roi = (20,5,120,90), x_stride = 5 , area_threshlod = 100 , pixels_threshold = 200 , merge = True)

        for vic in vic_blb:
            if filterblb(vic) and  AreaConditions(vic):
                # try:
                rec = img.draw_rectangle(vic.rect(), color =(255 , 0 , 0) )

                try:
                    img = img.crop(roi = (vic.x()-10 , vic.y()-5 , vic.w()+20 , vic.h()+10))

                except Exception:
                    lambda: None

                for l in img.find_lines(threshold=3500, theta_margin=20, rho_margin=20):

                    lines.append(l.theta())
                try:
                    if lines[0] != 90 or lines[0] !=0 :
                        # img = img.crop(roi = (vic.x()- 10 , vic.y()-5 , vic.w()+10 , vic.h()+20))
                        img = img.rotation_corr(0, 0, -(lines[0]))
                        # break

                        second_blb = img.find_blobs([(150 , 255)])
                        for b in second_blb:
                            if LittleAreaConditions(b):
                                rec = img.draw_rectangle(b.rect(), color =(255 , 0 , 0) )
                                img = img.crop(roi = (b.x(), b.y(), b.w(), b.h()))

                except Exception:
                    lambda: None
                # print(lines)

            # except Exception:



        block_width = img.width() // 3
        block_height = img.height() // 3

        binary_matrix = np.zeros((3, 3), dtype = np.uint8)


        for i in range(3):
            for j in range(3):

                try:
                    block = img.copy(roi=(j * block_width, i * block_height, block_width, block_height))

                except Exception:
                    None

                stats = block.get_statistics()
                avg_color = stats.mean()

                binary_matrix[i, j] = 1 if avg_color > 40 else 0

        # print(binary_matrix)

        for letter, patterns_list in patterns.items():

            for pattern in patterns_list:
                if pattern.shape == binary_matrix.shape:
                    if np.all(pattern == binary_matrix):
                        # print(style.MAGENTA + "Detected letter ------>", letter, style.RESET)
                        print(style.CYAN , letter, style.RESET)
                        FoundVictim(letter)
                        green_led.on()
                        green_led.off()

        # reset()
