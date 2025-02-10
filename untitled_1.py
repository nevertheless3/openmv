import sensor, time , image , math
from ulab import numpy as np

RED , GREEN , YELLOW , BLACK= 0,1,2,3

thresholds=[( 0,  50 , 20,  70,  0,  70),
            ( 30, 40,  -39, -29,  18, 28),
            (40, 70, -20 , 0, 20 , 40),
            (0 , 50)]


patterns = {
    'H': [
        np.array([[1, 0, 1],
                  [1, 1, 1],
                  [1, 0, 1]])
    ],

    'S': [
        np.array([[1, 1, 1],
                  [0, 1, 0],
                  [1, 1, 1]]),

        np.array([[1, 1, 1],
                  [1, 1, 1],
                  [1, 1, 1]]),

        np.array([[1, 1, 1],
                  [1, 1, 0],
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

def func():
    pass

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


def ColorDetection(img):

    for b in blob_listYellow:
        img.draw_rectangle(b.rect(), color=(255, 255, 0), thickness=2)
        img.draw_cross(b.cx(), b.cy(), color=(255, 255, 0), thickness=1)
        print("Yellow blob found at:", b.cx(), b.cy())

    for b in blob_listRed:
        if CheckRect(b) == True:
            img.draw_rectangle(b.rect(), color=(255, 0, 0), thickness=2)
            img.draw_cross(b.cx(), b.cy(), color=(255, 0, 0), thickness=1)
            print("Red blob found at:", b.cx(), b.cy())

    for b in blob_listGreen:
        img.draw_rectangle(b.rect(), color=(0, 255, 0), thickness=2)
        img.draw_cross(b.cx(), b.cy(), color=(0, 255, 0), thickness=1)
        print("Green blob found at:", b.cx(), b.cy())

def VictimDetection(img):
    block_width = img.width() // 3
    block_height = img.height() // 3

    binary_matrix = np.zeros((3, 3), dtype = np.uint8)

    for i in range(3):
        for j in range(3):

            block = img.copy(roi=(j * block_width, i * block_height, block_width, block_height))
            stats = block.get_statistics()
            avg_color = stats.mean()

            binary_matrix[i, j] = 1 if avg_color < 150 else 0

    # print(binary_matrix)

    for letter, patterns_list in patterns.items():

        for pattern in patterns_list:
            if pattern.shape == binary_matrix.shape:
                if np.all(pattern == binary_matrix):
                    print("Detected letter:", letter)
                    break

while True:
    clock.tick()
    img = sensor.snapshot()

    blob_listYellow = img.find_blobs([thresholds[YELLOW]], pixels_threshold=400)
    blob_listRed = img.find_blobs([thresholds[RED]], pixels_threshold=400)
    blob_listGreen = img.find_blobs([thresholds[GREEN]], pixels_threshold=500)

    if len(blob_listGreen) != 0 or len(blob_listRed) != 0 or len(blob_listYellow) != 0:
        ColorDetection(img)
    else:
        img.to_grayscale()
        img.binary([(100,255)])
        img.mean(7 , threshold=True , offset=20)
        img.gaussian(2)
        img.lens_corr(1.8)

        vic_blb = img.find_blobs([thresholds[BLACK]], roi = (62,53,189,146) ,pixels_threshold=500, area_threshold=100, merge=True)
        # for i in range(vic_blb):
        #     vic = vic_blb[i]
        for vic in vic_blb:
            try:
                rec = img.draw_rectangle(vic.rect(), color =(255 , 0 , 0) )
                img = img.crop(roi = (vic.x() , vic.y() , vic.w() , vic.h()))

            except Exception:
                raise Exception('I don\'t know tf I\'m supposed to do with this')

        VictimDetection(img)
