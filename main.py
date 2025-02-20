#   |H|         |H|     |-------------|     |U
#   |H|         |H|     |SSSSSSSSSSSSS|     |U
#   |H|         |H|     |SSS----------|     |U
#   |H|---------|H|     |SSS|               |U
#   |H H H H H H H|     |SSS----------|     |U
#   |H|---------|H|     |SSSSSSSSSSSSS|     |U
#   |H|         |H|     |--------|SSSS|     |U
#   |H|         |H|              |SSSS|     |U
#   |H|         |H|     |SSSSSSSSSSSSS|     |U
#                       |-------------|     ---------       |

import sensor , time , utime , pyb , omv

from pyb import LED, Pin


sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QQVGA)
sensor.skip_frames(time=50)
sensor.set_gainceiling(8)

data0 = Pin('P7', Pin.OUT_PP)
data1 = Pin('P8', Pin.OUT_PP)
data2 = Pin('P1', Pin.IN)
data3 = Pin('P9', Pin.IN)

clock = time.clock()

thresholdRed = ( 10,  40 , 30,  60,  10,  40)
thresholdGreen = ( 5, 20,  -25, 0,  0,   20)
thresholdyellow = (35, 65 , 0 , 30, 40 , 60)
thresholdBlackfilter = (0 , 30 , -10 , 10 , -10 , 10)

third_yellow = ( 50,70 , -10,10 , 10,60)
third_red = ( 40,65 , 20,60 , 10,50)
third_green = (25,50 , -50,-15 , 10,50)

pattern = []
check_w , check_h = 0 , 0
BestCount = 3
finishcolor = 0

counter = [0,0,0] #0 -> H  1 -> S  2 -> U

green_led = pyb.LED(2)
Red_led = pyb.LED(1)
Blue_led = pyb.LED(3)

min_degree = 1
max_degree= 179

kernel_size = 1  # 3x3==1, 5x5==2, 7x7==3, etc.
kernel2 = [1,2,1,2,4,2,1,2,1]

def BlobFilter(blobData):
    if (blobData.area() < 200):
        return True
    elif (blobData.w()<10  or blobData.h()<10 or blobData.w() > 80  or blobData.h() > 80 ):
        return True
    elif 0.1 > blobData.pixels() / blobData.area() or blobData.pixels() / blobData.area() > 0.8:
        return True
    elif 0.5 > blobData.w() / blobData.h() or blobData.w() / blobData.h()  > 2:
        return True
    elif 0.5 > blobData.h() / blobData.w() or blobData.h() / blobData.w()  > 2:
        return True
    else:
        return False
def linefilter(lines):
    if (lines[4] > 60 ):
        return True
    else:
        return False

def round(num,x):
    b = int(x-(num%x))
    a = num
    if (int(num % x)) != 0:
        for num in range(num,num+x,1):
            if ((num % x) == 0):
                a = num
    return a , b

def second_colorfilter(BlobData):
    if BlobData.area() < 100 :
        print("A")
        return True
    if BlobData.pixels() / BlobData.area() < 0.6 :
        return True
    else:
        return False

def colorFilter(blobData):
    if blobData.pixels() > 5000:
        return True
    if (blobData.w()>80  or blobData.h()>80):
        return True
    if (blobData.w()<10  or blobData.h()<15):
        return True
    if blobData.area() < 300:
        return True
    elif blobData.h()/blobData.w() < 0.3 or blobData.h()/blobData.w() > 3:
        return True
    elif blobData.y() < 10 :
        return True
    elif (blobData.y()+blobData.h() > 100 ):
        return True
    elif (blobData.pixels() / blobData.area() < 0.7):
        return True
    else:
       return False

def Nothing():
    data0.high()
    data1.high()

def seperate():
    img.draw_rectangle(0,0,30,120,(255,0,255),1,True)
    img.draw_rectangle(0,0,160,10,(255,0,255),1,True)
    img.draw_rectangle(130,0,30,120,(255,0,255),1,True)
    img.draw_rectangle(0,110,160,10,(255,0,255),1,True)

while True:
    clock.tick()

    if data2.value() == True :
        Nothing()
        img = sensor.snapshot()
        img.lens_corr(1.8)
        blob_listYellow= img.find_blobs([thresholdyellow], x_stride=5, y_stride=5, pixels_threshold=400,roi = (50,10,60,70))#l = (90,0,70,80) r = (10,0,70,80)
        blob_listRed = img.find_blobs([thresholdRed], x_stride=5, y_stride=5, pixels_threshold=400,roi = (50,10,60,70))#l=(90,0,70,80) r = (10,0,70,80)
        blob_listGreen= img.find_blobs([thresholdGreen], x_stride=5, y_stride=5, pixels_threshold = 500,roi = (50,10,60,70))#l = (90,0,70,80) r = (10,0,70,80)

        if (len(blob_listYellow) != 0 or len(blob_listRed)!= 0  or len(blob_listGreen)!=0):

            for b in blob_listYellow:
                if colorFilter(b) == True:
                    continue
                elif b.code() & 1 : #b.code = 1,2,4
                    img.draw_rectangle(b.rect(), color=(255,255,0), thickness=2)
                    img.draw_cross(b.cx(), b.cy(), color=(255,255,0), thickness=1)
                    green_led.on()
                    print ("yellow FOUND")
                    data1.low()
                    utime.sleep_ms(150)
                    green_led.off()
                    Nothing()

            for b in blob_listRed:
                if colorFilter(b) == True:
                    continue
                elif b.code() & 1: #b.code = 1,2,4
                    img.draw_rectangle(b.rect(), color=(255,0,0), thickness=2)
                    img.draw_cross(b.cx(), b.cy(), color=(255,0,0), thickness=1)
                    green_led.on()
                    print ("RED FOUND")
                    data0.low()
                    data1.low()
                    utime.sleep_ms(150)
                    green_led.off()
                    Nothing()

            for b in blob_listGreen: #b.code = 1,2,4
                if colorFilter(b) == True:
                    continue
                elif b.code() & 1  :
                    img.draw_rectangle(b.rect(), color=(0,255,0), thickness=2)
                    img.draw_cross(b.cx(), b.cy(), color=(0,255,0), thickness=1)
                    green_led.on()
                    print ("GREEN FOUND")
                    data0.low()
                    utime.sleep_ms(150)
                    green_led.off()
                    finishcolor=0

        else:
            # Check Filter
            lines = []
            img.to_grayscale()
            img.gaussian(2)
            img.mean(5 , threshold=True , offset=20 , invert=True) #change ----> offset
            img.binary([(0,100)],invert = True)

            img_backup = img.copy()

            blb = img.find_blobs([(200,255)] , roi = (20,5,120,90), x_stride = 5 , area_threshlod = 100 , pixels_threshold = 200 , merge = True)

            if (len(blb) > 0):

                for a in range(len(blb)):

                    blob = blb[a]

                    if (BlobFilter(blob) == False):

                        if a >= 1:
                            img = img_backup.copy()

                        img = img.crop(roi = (blob.x()-10,blob.y()-5,blob.w()+20,blob.h()+10))

                        for l in img.find_lines(threshold=3500, theta_margin=20, rho_margin=20):

                            if (linefilter(l) == False ):

                                lines.append(l.theta())

                        try:
                            img.rotation_corr(0,0,-(lines[0]))

                        except Exception:
                            pass

                        blbs = img.find_blobs([(200,255)])

                        img3 = img.copy()

                        if len(blbs) > 0 :

                            for r in range(len(blbs)):

                                pattern = []
                                B = blbs[r]

                                if (BlobFilter(B) == False):

                                    if (r >= 1):
                                        img = img3.copy()

                                    x , y , width , height = B.x() , B.y() , B.w() , B.h()
                                    d0 , d1 = int(B.w()/3) , int(B.h()/3)

                                    if B.w() % 3 != 0 :
                                        if B.x() > 1:
                                            x = B.x()-1
                                        if img.width() > B.x()+round(B.w(),3)[0]:
                                            width = round(B.w(),3)[0]
                                            d0 = int(width/3)

                                    if B.h() % 3 != 0 :
                                        if B.y() > 1:
                                            y = B.y()-1
                                        if img.height() > B.y()+round(B.h(),3)[0]:
                                            height = round(B.h(),3)[0]
                                            d1 = int(height/3)

                                    img = img.crop(roi = (x,y,width,height))
                                    n = 3

                                    i,j = 0,0

                                    for i in range(n):

                                        for j in range(n):
                                            blb_roi = (int(d0*i),int(d1*j),d0,d1)
                                            blck = img.find_blobs([(200,255)] , roi = blb_roi)
                                            sm = 0
                                            for bl in blck:
                                                sm += bl.pixels()
                                            if (sm / (d0*d1) > 0.2):
                                                pattern.append(1)
                                            else:
                                                pattern.append(0)

                                    q = 0

                                    for i in range(len(pattern)):
                                        if pattern[i] == 0 :
                                            q += 1

                                    sum_up , sum_buttom , sum_left , sum_right = 0,0,0,0
                                    check_w , check_h = False , False

                                    for blob_up in img.find_blobs([(200,255)], roi = (0,int(B.h()%5),B.w(),int(B.h()/5)+int(B.h()%5))):
                                        sum_up += blob_up.pixels()

                                    for blob_down in img.find_blobs([(200,255)], roi = (0,int((B.h()*4)/5)-int(B.h()%5),B.w(),int(B.h()/5)+int(B.h()%5))):
                                        sum_buttom += blob_down.pixels()

                                    if sum_up != 0:
                                        if (0.4 < sum_buttom / sum_up < 2.5):
                                            check_w = True
                                        else:
                                            check_w = False

                                    for blob_left in img.find_blobs([(200,255)], roi = (0,0,int(B.w()/5)+int(B.w()%5),B.h())):
                                        sum_left += blob_left.pixels()

                                    for blob_right in img.find_blobs([(200,255)], roi = (int((B.w()*4)/5)-int(B.w()%5),0,int(B.w()/5)+int(B.w()%5),B.h())):
                                        sum_right += blob_right.pixels()

                                    if sum_right != 0 :
                                        if (0.4 < sum_left / sum_right < 2.5):
                                            check_h = True
                                        else:
                                            check_h = False

                                    if (counter[0] > BestCount):
                                        print('H found')
                                        if data3.value() == True:
                                            data0.low()
                                            data1.low()
                                            green_led.on()
                                            utime.sleep_ms(150)
                                            green_led.off()
                                            counter = [0,0,0]
                                            Nothing()
                                        else:
                                            while data3.value() == False :
                                                data0.low()
                                                data1.low()
                                                green_led.on()
                                            utime.sleep_ms(150)
                                            green_led.off()
                                            counter = [0,0,0]
                                            Nothing()
                                    elif counter[1] > BestCount:
                                        print("S Found")
                                        if data3.value() == True:
                                            data1.low()
                                            green_led.on()
                                            utime.sleep_ms(150)
                                            green_led.off()
                                            counter = [0,0,0]
                                            print(pattern)
                                            Nothing()

                                        else :
                                            while data3.value() == False:
                                                data1.low()
                                                green_led.on()
                                            utime.sleep_ms(150)
                                            green_led.off()
                                            counter = [0,0,0]
                                            Nothing()
                                    elif counter[2] > BestCount:
                                        print("U Found")
                                        if data3.value() == True:
                                            data0.low()
                                            green_led.on()
                                            utime.sleep_ms(150)
                                            green_led.off()
                                            counter = [0,0,0]
                                            Nothing()
                                        else:
                                            while data3.value() == False:
                                                data0.low()
                                                green_led.on()
                                            utime.sleep_ms(150)
                                            green_led.off()
                                            counter = [0,0,0]
                                            Nothing()
                                    else :
                                        if check_w == True or check_h == True:
                                            if q == 2 :
                                                if pattern == [1,1,1,
                                                               0,0,1,
                                                               1,1,1]:
                                                    counter[2]+=1
                                                if pattern == [1,1,1,
                                                               1,0,0,
                                                               1,1,1]:
                                                    counter[2]+=1
                                                if pattern == [1,0,1,
                                                               1,0,1,
                                                               1,1,1]:
                                                    counter[2]+=1
                                                if pattern == [1,1,1,
                                                               1,0,1,
                                                               1,0,1]:
                                                    counter[2]+=1
                                                if pattern == [1,0,1,
                                                               1,1,1
                                                              ,1,0,1]:
                                                    counter[0]+=1
                                                if pattern == [1,1,1,
                                                               0,1,0,
                                                               1,1,1]:
                                                    counter[0]+=1
                                                elif (pattern == [0,1,1,
                                                                  1,1,1,
                                                                  1,1,0]):
                                                    if (0.15 < sum_up / (B.pixels()) < 0.8 and 0.15 < sum_buttom / (B.pixels()) < 0.8):
                                                        if (0.15 < sum_left / (B.pixels()) < 0.8 and 0.15 < sum_right / (B.pixels()) < 0.8):
                                                            if B.pixels()/B.area() < 0.45:
                                                                counter[1] += 1
                                                elif (pattern == [1,1,0,
                                                                  1,1,1,
                                                                  0,1,1]):
                                                    if (0.15 < sum_up / (B.pixels()) < 0.8 and 0.15 < sum_buttom / (B.pixels()) < 0.8):
                                                        if (0.15 < sum_left / (B.pixels()) < 0.8 and 0.15 < sum_right / (B.pixels()) < 0.8):
                                                            if B.pixels()/B.area() < 0.45:
                                                                counter[1] += 1
                                            elif q < 2 : #check q
                                                if (pattern[4] * pattern[3] * pattern[5] == 1 or pattern[1] * pattern[7] * pattern[4] == 1):
                                                    if (0.2 < sum_up / (B.pixels()) < 0.8 and 0.2 < sum_buttom / (B.pixels()) < 0.8):
                                                        if (0.15 < sum_left / (B.pixels()) < 0.8 and 0.2 < sum_right / (B.pixels()) < 0.8):
                                                            if B.pixels()/B.area() < 0.55:
                                                                counter[1] += 1


    else :
        img = sensor.snapshot()
        img.lens_corr(3)
        img.draw_rectangle(0,0,20,120,(255,255,255),1,True)
        img.draw_rectangle(140,0,20,120,(255,255,255),1,True)

        yellow_blb = img.find_blobs([third_yellow],roi = (25,90,110,20), x_stride = 10 , pixels_threshold = 400 , merge = True )
        red_blb = img.find_blobs([third_red],roi = (25,90,110,20), x_stride = 5 , pixels_threshold = 400 , merge = True  )
        green_blb = img.find_blobs([third_green],roi = (25,90,110,20), x_stride = 5 , pixels_threshold = 400 , merge = True )

        if len(yellow_blb) != 0 or len(red_blb) != 0 or len(green_blb) != 0 :
            for blobs in yellow_blb :
                if second_colorfilter(blobs) == False :
                    if blobs.code() == 1:
                        img.draw_rectangle(blobs.x(),blobs.y(),blobs.w(),blobs.h(),(255,255,0),1,False)
                        print("yellow")
                        data1.low()
                        green_led.on()
                        utime.sleep_ms(150)
                        green_led.off()
                        Nothing()
            for blobs in red_blb :
                if second_colorfilter(blobs) == False :
                    if blobs.code() == 1:
                        img.draw_rectangle(blobs.x(),blobs.y(),blobs.w(),blobs.h(),(255,0,0),1,False)
                        print("red")
                        data0.low()
                        data1.low()
                        green_led.on()
                        utime.sleep_ms(150)
                        green_led.off()
                        Nothing()
            for blobs in green_blb :
                if second_colorfilter(blobs) == False :
                    if blobs.code() == 1:
                        img.draw_rectangle(blobs.x(),blobs.y(),blobs.w(),blobs.h(),(0,255,0),1,False)
                        print("green")
                        data0.low()
                        green_led.on()
                        utime.sleep_ms(150)
                        green_led.off()
                        Nothing()

    print(clock.fps())
    # print(data2.value(),'---------------')
