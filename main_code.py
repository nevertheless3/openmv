import sensor, time , image , math, utime , time, pyb
from ulab import numpy as np
from pyb import LED
from machine import Pin

RED , GREEN , YELLOW , WHITE= 0,1,2,3

green_led = pyb.LED(2)
red_led = pyb.LED(1)
blue_led = pyb.LED(3)

#MUST BE CHANGED///////////////////////////////////////////////////////
PIN3 = Pin('P5', Pin.OUT)
PIN4 = Pin('P6', Pin.OUT)


RED_THRESH = (10, 40, 18, 60, -15, 40)
RED_THRESH2 = (40, 60,20, 45, -18, 0)
RED_THRESH3 = (60, 70,20, 35, -18, 0)
GREEN_THRESH = (25, 40, -21, 0, -15, 10)
GREEN_THRESH2 = (40 , 60 , -28 , -8 , -10 , 10)
GREEN_THRESH3 = (60 , 74 , -28 , -16 , -21 , -6)
YELLOW_THRESH = (60, 73, 5, 24, 15, 35)
YELLOW_THRESH2 = (56, 72, -14,12, 2, 21)
YELLOW_THRESH3 = (75, 85, -6 ,17, -9, 9)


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



kernel = [0 , 1 , 0,
          1 , 2  ,1,
          0 , 1 , 0]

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

        np.array([[0, 1, 1],
                  [1, 1, 1],
                  [1, 1, 0]]),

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
sensor.set_auto_exposure(False, exposure_us=57200)
sensor.set_gainceiling(8)
sensor.skip_frames(time=2000)


clock = time.clock()

def AreaConditions(blob):
    # print(blob.pixels() , blob.area(), blob.w() , blob.pixels() / blob.area() , blob.h() / blob.w(), blob.w() / blob.h(),blob.x() ,blob.x() + blob.w() ,blob.y())
    return (
        7000 >= blob.pixels() >= 100 and
        7000 >= blob.area() >= 200 and
        10 <= blob.w() <= 80 and
        0.1 <= blob.pixels() / blob.area() <= 0.8 and
        0.5 <= blob.w() / blob.h() <= 2 and
        0.5 <= blob.h() / blob.w() <= 2 and
        20 < blob.x() and
        blob.x() + blob.w() < 140
        # 10 < blob.y() < 100
    )
def LittleAreaConditions(blob):
    return (
        0.5 <= blob.w() / blob.h() <= 2 and
        0.5 <= blob.h() / blob.w() <= 2 and
        blob.pixels() >= 100
)


def ColorBlobsConditions(blob):
    width = blob.w()
    height = blob.h()
    blob_area = blob.w() * blob.h()

    return(
    0.75 <= width / (height + 10**-6) <= 1.5 and
    300 < blob_area < 5000
    )

def reset():
    PIN3.low()
    PIN4.low()


def filter_color(blob_flt):
    for i in range(len(blob_flt)):
        print(blob_flt[i].area())

        aspect_ratio = blob_flt[i].w() / blob_flt[i].h()
        if not (0.25 < aspect_ratio < 1.75):
            # print('Blob aspect ratio is out of range.')
            return False

        pixel_density = blob_flt[i].pixels() / blob_flt[i].area()
        if pixel_density <= 0.5:
            # print('Blob pixel density is too low.')
            return False


        if not (10 <= blob_flt[i].x() < 150) or not (10 <= blob_flt[i].y() < 100):
            # print('Blob is out of x or y range.')
            return False

        if blob_flt[i].area() > 4000:
            print('hiii')
            return False

        return i


def FoundVictim(letter):
    global timer1, counter
    timer = pyb.millis()
    if timer - timer1 <= 2000 or counter == 0:
        # print(timer - timer1,counter)
        if letter == 'U' or letter == 'green': #11
            PIN3.high()
            PIN4.high()
            # print(PIN3.value(), PIN4.value())
            if counter == 0:
                timer1 = pyb.millis()
                counter = 1
            green_led.on()
            time.sleep(0.2)
            green_led.off()


        elif letter == 'H' or letter== 'red' : #10
            PIN3.high()
            PIN4.low()
            # print(PIN3.value(), PIN4.value())
            if counter == 0:
                timer1 = pyb.millis()
                counter = 1

            red_led.on()
            time.sleep(0.2)
            red_led.off()



        elif letter == 'S' or letter == 'yellow ': #01
            PIN3.low()
            PIN4.high()
            # print(PIN3.value(), PIN4.value())
            if counter == 0:
                timer1 = pyb.millis()
                counter = 1

            blue_led.on()
            time.sleep(0.2)
            blue_led.off()

        else:
            reset()

    else:
        # print(timer - timer1,counter)
        if counter == 1:
            reset()
            counter = 0
            # print(style.BLUE , 'finisheddddddd', style.RESET)


def CheckBlob(blob, THRESH):

    block_width = blob.width() // 4
    block_height = blob.height() // 4
    avg_color = None
    count = 0

    for i in range(4):
        for j in range(4):

            block = blob.copy(roi=(j * block_width, i * block_height, block_width, block_height))

            avg_color = block.get_statistics()
            l_average = avg_color.l_mean()
            a_average = avg_color.a_mean()
            b_average = avg_color.b_mean()
            for thresh in THRESH:
                if l_average in range(thresh[0] , thresh[1]) and a_average in range(thresh[2] ,thresh[3]) and b_average in range(thresh[4] , thresh[5]):
                    count += 1


    if count  >= 12:
        print(count)
        return True
    else:
        print(count)
        return False


while True:
    region_of_interest = (57,2,103,108)
    clock.tick()
    img = sensor.snapshot()
    img.gamma_corr(gamma = 1.5, contrast=0.8, brightness=0.09)
    is_color = False

    all_red_blobs = [RED_THRESH] + [RED_THRESH2] + [RED_THRESH3]
    red_blobs = img.find_blobs(all_red_blobs , roi = region_of_interest , area_threshlod = 800 , pixels_threshold = 200 , merge = True)

    all_green_blobs =[GREEN_THRESH] + [GREEN_THRESH2] + [GREEN_THRESH3]
    green_blobs1 = img.find_blobs(all_green_blobs , roi = region_of_interest , area_threshlod = 800 , pixels_threshold = 200 , merge = True)

    all_yellow_blobs = [YELLOW_THRESH] + [YELLOW_THRESH2]
    yellow_blobs2 = img.find_blobs(all_yellow_blobs , roi = region_of_interest , area_threshlod = 100 , pixels_threshold = 200 , merge = True)


    if (len(red_blobs) > 0 or len(green_blobs1) > 0 or len(yellow_blobs2) > 0) :
        # print('hiiiiii1')
        if filter_color(red_blobs) != False or filter_color(yellow_blobs2) != False or filter_color(green_blobs1) != False :
            if red_blobs:
                for blob in red_blobs:
                    img_copy = img.copy(roi = (blob.rect()))
                    if CheckBlob(img_copy, all_red_blobs):
                        is_color = True
                        img.draw_rectangle(blob.rect(), color=(255, 0, 0))  # Draw red rectangle
                        img.draw_cross(blob.cx(), blob.cy(), color=(255, 0, 0))  # Draw red cross
                        FoundVictim('red')
                        reset()

            if green_blobs1:
                for blob in green_blobs1:
                    img_copy = img.copy(roi = (blob.rect()))
                    if CheckBlob(img_copy, all_green_blobs):
                        is_color = True
                        img.draw_rectangle(blob.rect(), color=(0, 255, 0))  # Draw green rectangle
                        img.draw_cross(blob.cx(), blob.cy(), color=(0, 255, 0))  # Draw green cross
                        FoundVictim('green')
                        reset()

            if yellow_blobs2:
                for blob in yellow_blobs2:
                    img_copy = img.copy(roi = (blob.rect()))
                    CheckBlob(img_copy, all_yellow_blobs)
                    if CheckBlob(img_copy, all_yellow_blobs):
                        is_color = True
                        if blob.area() < 4000:
                            img.draw_rectangle(blob.rect(), color=(255, 255, 0))  # Draw yellow rectangle
                            img.draw_cross(blob.cx(), blob.cy(), color=(255, 255, 0))
                            FoundVictim('yellow')
                            reset()


    if is_color == False:
        is_blob = False
        lines = []
        img.gaussian(4)
        img.mean(4, threshold=True, offset=3 , invert=True)
        img.lens_corr(strenght = 1.8)
        vic1 = img.find_blobs([(80,100,-10,10,-10,10)] , x_stride = 5 , area_threshlod = 100 , pixels_threshold = 100 , merge = True)
        for vic in vic1:
            if AreaConditions(vic):
                print('hellllo')
                is_blob = True
                try:
                    img = img.crop(roi = (vic.x()-int(vic.w()/10),vic.y()-int(vic.h()/10),vic.w()+int(vic.w()/5),vic.h()+int(vic.h()/5)))

                except Exception:

                    lambda: None

                for l in img.find_lines(threshold=2600, theta_margin=10, rho_margin=20):

                    lines.append(l.theta())
                try:
                    if lines[0] != 90 or lines[0] !=0 :
                        img = img.rotation_corr(0, 0, -(lines[0]))

                        second_blb = img.find_blobs([(80,100,-10,10,-10,10)])
                        for b in second_blb:
                            if LittleAreaConditions(b):
                                # print('----------',b.rect())
                                img = img.crop(roi = (b.rect()))

                except Exception:
                    lambda: None

        if is_blob:
            block_width = img.width() // 3
            block_height = img.height() // 3

            binary_matrix = np.zeros((3, 3), dtype = np.uint8)

            count_avg = 0
            for i in range(3):
                for j in range(3):

                    try:
                        block = img.copy(roi=(j * block_width, i * block_height, block_width, block_height))
                    except Exception:
                        None

                    stats = block.get_statistics()
                    avg_color = stats.mean()

                    if avg_color > 250:
                        count_avg += 1

                    if count_avg > 1:
                        continue

                    binary_matrix[i, j] = 1 if avg_color > 20 else 0
            print(binary_matrix)
            for letter, patterns_list in patterns.items():

                for pattern in patterns_list:
                    if pattern.shape == binary_matrix.shape:
                        if np.all(pattern == binary_matrix):
                            print(style.MAGENTA + "Detected letter ------>", letter, style.RESET)
                            FoundVictim(letter)

            reset()

        # print(clock.fps())


    # print(PIN3.value() , PIN4.value())
