import sensor, time , image , math, utime , time, pyb
from ulab import numpy as np
from pyb import LED
from machine import Pin
import tf
import os

Names = ['H','S','U', 'else']
net ="hsu_model_optimized.tflite"

green_led = pyb.LED(2)
red_led = pyb.LED(1)
blue_led = pyb.LED(3)

#MUST BE CHANGED///////////////////////////////////////////////////////
PIN3 = Pin('P5', Pin.OUT)
PIN4 = Pin('P6', Pin.OUT)


RED_THRESH = (5, 40, 18, 60, -15, 40)
GREEN_THRESH = (6,25,-40,-8,7,35)
YELLOW_THRESH = (35,65,-15,17,33,55)
THRESHOLD= [RED_THRESH ,GREEN_THRESH,YELLOW_THRESH]
COLORS =[0,(255,0,0),(0,255,0),0,(255,215,0),0,0,0,0]
pixels = [0,0,0,0,0,0,0,0]
LIGHTNING = (90, 100, -128, 127, -128, 127)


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


sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QQVGA)
sensor.skip_frames(time=100)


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

        np.array([[1, 1, 0],
                  [1, 1, 1],
                  [0, 1, 1]]),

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


clock = time.clock()

def argmax (l):
    a=0
    for i in range(len(l)):
        if l[i]>l[a]:
            a=i;
    return a;

def AreaConditions(blob):
    return (
        7000 >= blob.pixels() >= 200 and
        7000 >= blob.area() >= 200 and
        10 <= blob.w() <= 80 and
        0.1 <= blob.pixels() / blob.area() <= 0.8 and
        0.5 <= blob.w() / blob.h() <= 2 and
        0.5 <= blob.h() / blob.w() <= 2 and
        20 < blob.x() and
        blob.x() + blob.w() < 140 and
        10 < blob.y() < 100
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


def filter_color(blob):
    aspect_ratio = blob.w() / blob.h()
    if not (0.25 < aspect_ratio < 1.75):
        print('hello')
        return False

    # pixel_density = blob.pixels() / blob.area()
    # if not(0.1<= pixel_density <= 0.8):
    #     print('yes')
    #     return False

    # if not (10 <= blob.x() < 150) or not (10 <= blob.y() < 100):
    #     print('helrfglo')
    #     return False

    if blob.area() > 4000:
        print('oooiiii')
        return False
    if blob.pixels() > 5500:
        print('iiiiiioooo')
        return False
    else:
        return True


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


def CheckBlob(blob, THRESH, code):
    block_width = blob.width() // 4
    block_height = blob.height() // 4
    avg_color = None
    count = 0

    if code == 4:
        thresh = THRESHOLD[2]
    elif code == 1:
        thresh = THRESHOLD[0]
    elif code == 2:
        thresh = THRESHOLD[1]

    for i in range(4):
        for j in range(4):

            block = blob.copy(roi=(j * block_width, i * block_height, block_width, block_height))

            avg_color = block.get_statistics()
            l_avg = avg_color.l_mean()
            a_avg = avg_color.a_mean()
            b_avg = avg_color.b_mean()

            try:
                if (thresh[0] <= l_avg <= thresh[1]) and \
                    (thresh[2] <= a_avg <= thresh[3]) and \
                    (thresh[4] <= b_avg <= thresh[5]):
                        count += 1
            except:
                None


    if count  >= 12:
        print(count)
        return True
    else:
        print(count)
        return False


while True:
    region_of_interest = (57,2,103,108)
    clock.tick()
    img = sensor.snapshot().gamma_corr(gamma=0.5, contrast=1.0, brightness=0.0)
    is_color = False
    blbs= img.find_blobs(THRESHOLD,area_threshold=100,pixels_threshold =150,roi=region_of_interest,merge= True)
    if len(blbs)>0:
        print("found clr")
        for b in blbs:
            if filter_color(b)!= False :
                blob_img = img.copy(roi = (b.x(),b.y(),b.w(),b.h()))
                if CheckBlob(blob_img, THRESHOLD, b.code()):
                    img.draw_rectangle(b.x(),b.y(),b.w(),b.h(),COLORS[b.code()],3,False)
                    img.draw_cross(b.cx(),b.cy())

                    if b.code()==1:
                        is_color = True
                        print("red")
                    elif b.code()==2:
                        is_color = True
                        print("green")
                    elif b.code()==4:
                        is_color = True
                        print("yellow")

    if is_color == False:

        is_blob = False
        lines = []
        img.gaussian(4)
        img.mean(4, threshold=True, offset=3 , invert=True)
        img.lens_corr(strenght = 1.8)

        vic1 = img.find_blobs([(80,100,-10,10,-10,10)] , x_stride = 5 , area_threshlod = 100 , pixels_threshold = 200 , merge = True)
        for vic in vic1:
            if AreaConditions(vic):
                # print('hellllo')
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
            predicted_letter = None
            predicted_letter2 = None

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

            for letter, patterns_list in patterns.items():

                for pattern in patterns_list:
                    if pattern.shape == binary_matrix.shape:
                        if np.all(pattern == binary_matrix):
                            predicted_letter = letter

            try:
                # sensor.set_pixformat(sensor.GRAYSCALE)
                timer = pyb.millis()
                let = argmax(tf.classify(net,img)[0][4])
                predicted_letter2 = Names[let]
                percantage = tf.classify(net , img)[0][4][let]
                timer1 = pyb.millis()
                if predicted_letter == predicted_letter2:
                    print(style.MAGENTA + "Detected letter ------>", predicted_letter, style.RESET)
                    print('hiii' ,timer1 - timer)
                    FoundVictim(predicted_letter)

                else:
                    pass
                    print(style.RED ,'-------' , predicted_letter , predicted_letter2, '-------',style.RESET)
                    print(binary_matrix)

            except Exception:
                pass





    print(clock.fps())
