import cv2
import numpy as np

def shape_detection(img):
    # make img grayscale
    grayscale = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # use adaptive threshold, which calculates threshold based on nearby pixels
    threshold = cv2.adaptiveThreshold(grayscale,255,cv2.ADAPTIVE_THRESH_MEAN_C,\
                cv2.THRESH_BINARY,5,0)

    # because foreground shapes are coloured black and background white, while contouring needs it other way around
    threshold_inv = cv2.bitwise_not(threshold)

    # old version that caused edges of shapes to not be considered properly
    # new_img = block_threshold(threshold_inv_blur, 10, 0.65) - FUNCTION COMMENTED AND WRITEN AT THE END

    # blur to remove the noise in the background
    threshold_inv_blur = cv2.GaussianBlur(threshold_inv, (31,31), 0)

    # a binary threshold to make the background and foreground definitively black and white respectively
    _, processed_img = cv2.threshold(threshold_inv_blur, 150, 255, cv2.THRESH_BINARY)

    # opencv's function to calculate the contours
    contours, _ = cv2.findContours(processed_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # some of the background noise remains and gets calculated as contours
    # so taking only contours which enclose area greater than a threshold gives us the shapes
    large_contours = []
    min_area_threshold = 1000
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > min_area_threshold:
            large_contours.append(contour)
    return large_contours, processed_img

if __name__ == "__main__":

    # read image from file
    img = cv2.imread('PennAir 2024 App Static.png')

    # run shape detection from above
    large_contours, processed_img = shape_detection(img)

    # loop through every contour
    for contour in large_contours:
        # draw the contour on the original image
        cv2.drawContours(img, [contour], 0, (0, 0, 0), 3)

        # use opencv's moments to calculate the 'centroid' as the center
        M = cv2.moments(contour)
        cX = int(M["m10"] / M["m00"])
        cY = int(M["m01"] / M["m00"])

        # mark the center of the circle
        cv2.circle(img, (cX, cY), 6, (0, 0, 0), -1)

        # calculate width and height of the center's coordinates to then draw a white box behind them to make them readable
        (text_w, text_h), _ = cv2.getTextSize(f'{np.round([cX, cY])}',
                                      cv2.FONT_HERSHEY_SIMPLEX, 1, 2)
        cv2.rectangle(img, (cX-100, cY+90),(cX-100+text_w, cY+90-text_h*2), (255,255,255), -1)

        # write the coordinates of the center and the word center itself wherever the center is located
        cv2.putText(img, f'{np.round([cX, cY])}', (cX-100, cY+80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), thickness=3)
        cv2.putText(img, 'center', (cX-20, cY+20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0,0,0))

    # show the updated image and wait for a key press to close the image
    cv2.imshow('shapes', img)
    cv2.waitKey(0)


# def block_threshold(img, block_size, white_threshold=0.5):
#     output = img.copy()
#     h, w = img.shape
#
#     for y in range(0, h, block_size):
#         for x in range(0, w, block_size):
#             block = img[y:y+block_size, x:x+block_size]
#
#             white_pixels = np.sum(block > 127)
#             total_pixels = block.size
#
#             fraction = white_pixels / total_pixels
#
#             if fraction < white_threshold:
#                 output[y:y+block_size, x:x+block_size] = 0
#
#     return output
