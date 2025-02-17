import sensor, time , image , math, utime , time, pyb
from ulab import numpy as np
from pyb import LED
from machine import Pin

RED , GREEN , YELLOW , WHITE= 0,1,2,3

green_led = pyb.LED(2)
Red_led = pyb.LED(1)
Blue_led = pyb.LED(3)

#MUST BE CHANGED///////////////////////////////////////////////////////
PIN1 = Pin('P7', Pin.IN)
PIN2 = Pin('P8', Pin.IN)
PIN3 = Pin('P1', Pin.OUT_PP)
PIN4 = Pin('P9', Pin.OUT_PP)


thresholds=[( 10,  40 , 23,  60,  0,  40),
            ( 5, 20,  -25, 0,  0,   20),
            (35, 65 , 0 , 30, 40 , 60),
            (200 , 255)]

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



def FoundVictim(letter):

    if letter == 'U' or letter == 'green': #11
        for i in range(3):
            PIN3.high()
            PIN4.high()
            print(PIN3.value(), PIN4.value())
            # time.sleep(1)

    elif letter == 'H' or letter == 'red': #10
        for i in range(3):
            PIN3.high()
            PIN4.low()
            print(PIN3.value(), PIN4.value())
            # time.sleep(1)

    elif letter == 'S' or letter == 'yellow': #01
        for i in range(3):
            PIN3.low()
            PIN4.high()
            print(PIN3.value(), PIN4.value())
            # time.sleep(1)
'''
C1 (x, y)         C2 (x + w, y)
+------------------+
|                  |
|                  |
|                  |
|                  |
+------------------+
C4 (x, y + h)     C3 (x + w, y + h)
'''

def angle_between(v1, v2):
    return abs(math.degrees(math.atan2(v2[1], v2[0]) - math.atan2(v1[1], v1[0])))

def CheckRect(r):

    corners =   [(r.x(), r.y()), #C1
                (r.x() + r.w() , r.y()), #C2
                (r.x() + r.w() , r.y() + r.h()), #C3
                (r.x() , r.y() + r.h()) # C4
                ]

    v1 = (corners[1][0] - corners[0][0], 0)  # Top edge
    v2 = (corners[2][0] - corners[1][0], corners[2][1] - corners[1][1])  # Right edge
    v3 = (corners[3][0] - corners[2][0], 0)  # Bottom edge
    v4 = (0, corners[0][1] - corners[3][1])  #left edge

    angles = [angle_between(v1, v4),
              angle_between(v1, v2),
              angle_between(v2, v3)]

    print(angles)
    return all(abs(angle - 90) < 10 for angle in angles)


def DrawColorBlobs(blob_list, Color, thresh):
    for b in blob_list:
        print(CheckRect(b))
        img.draw_rectangle(b.rect(), color=(0 , 0 , 255), thickness=2)
        img.draw_cross(b.cx(), b.cy(), color=(0 , 0 , 255), thickness=1)
        print(f"{Color} blob found at:", b.cx(), b.cy())
        FoundVictim(Color)

while True:
    clock.tick()
    img = sensor.snapshot()

    blob_listYellow = img.find_blobs([thresholds[YELLOW]], pixels_threshold=400, roi= (25 , 90 ,110 ,20))
    blob_listRed = img.find_blobs([thresholds[RED]], pixels_threshold=400, roi= (25 ,90 ,110 ,20) )
    blob_listGreen = img.find_blobs([thresholds[GREEN]], pixels_threshold=500, roi = (25 , 90 ,110 , 20))

    if len(blob_listGreen) != 0 or len(blob_listRed) != 0 or len(blob_listYellow) != 0:
        DrawColorBlobs(blob_listYellow, 'yellow', thresholds[YELLOW])
        DrawColorBlobs(blob_listRed, 'red', thresholds[RED])
        DrawColorBlobs(blob_listGreen, 'green', thresholds[GREEN])
    else:
        lines = []

        img.to_grayscale()
        img.gaussian(2)
        img.mean(8 , threshold=True , offset=20 , invert=True) #change ----> offset
        img.binary([(0,100)],invert = True)
        img.lens_corr(strenght = 1.8)

        vic_blb = img.find_blobs([thresholds[WHITE]], roi = (20,5,120,90) ,pixels_threshold=500, area_threshold=100, merge=True)
        # for i in range(vic_blb):
        #     vic = vic_blb[i]
        for vic in vic_blb:
            print(AreaConditions(vic))
            if AreaConditions(vic):
                # try:
                # rec = img.draw_rectangle(vic.rect(), color =(255 , 0 , 0) )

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

                binary_matrix[i, j] = 1 if avg_color > 50 else 0

        # print(binary_matrix)

        for letter, patterns_list in patterns.items():

            for pattern in patterns_list:
                if pattern.shape == binary_matrix.shape:
                    if np.all(pattern == binary_matrix):
                        print(style.MAGENTA + "Detected letter ------>", letter, style.RESET)
                        FoundVictim(letter)

        # reset()





    # print(clock.fps())
