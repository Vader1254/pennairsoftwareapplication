import cv2
import numpy as np

def shape_detection(img):

    # convert img to Lab space colour format
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2Lab).astype(np.int16)

    # calculate differences with right and down neighbouring pixels
    d_right = np.linalg.norm(lab[:, :-1] - lab[:, 1:], axis=2)
    d_down  = np.linalg.norm(lab[:-1, :] - lab[1:, :], axis=2)

    # pad differences so they match original shape
    d_right = np.pad(d_right, ((0,0),(0,1)), mode="constant")
    d_down  = np.pad(d_down,  ((0,1),(0,0)), mode="constant")

    # check differences against threshold
    threshold = 2.5
    processed_img = np.where((d_right < threshold) | (d_down < threshold), 255, 0).astype(np.uint8)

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


# VERSION 2 - not using numpy matrix operations but for-loops - even slower

# import cv2
# import numpy as np
# from matplotlib import pyplot as plt
#
# def shape_detection(img):
#
#     # Convert to Lab color space (better for perceptual difference)
#     lab = cv2.cvtColor(img, cv2.COLOR_BGR2Lab)
#     h, w, _ = lab.shape
#
#     # Initialize edge map
#     processed_img = np.zeros((h, w), dtype=np.uint8)
#
#     # Threshold for sharp color change
#     threshold = 3
#
#     for y in range(h-1):
#         for x in range(w-1):
#             p1 = lab[y, x].astype(np.int16)
#             right = lab[y, x+1].astype(np.int16)
#             down = lab[y+1, x].astype(np.int16)
#
#             # Difference between vectors
#             d_right = np.linalg.norm(p1 - right)
#             d_down = np.linalg.norm(p1 - down)
#
#             if d_right < threshold or d_down < threshold:
#                 processed_img[y, x] = 255  # mark as homogenous area
#
#     # new_img = block_threshold(processed_img, 10, 0.65)
#
#     contours, _ = cv2.findContours(processed_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
#
#     large_contours = []
#     min_area_threshold = 1000
#     for contour in contours:
#         area = cv2.contourArea(contour)
#         if area > min_area_threshold:
#             large_contours.append(contour)
#     return large_contours, processed_img
#
# if __name__ == "__main__":
#
#     img = cv2.imread('PennAir 2024 App Static.png')
#
#     large_contours, processed_img = shape_detection(img)
#
#     for i, large_contour in enumerate(large_contours):
#         cv2.drawContours(img, [large_contour], 0, (0, 0, 0), 3)
#
#     for contour in large_contours:
#         M = cv2.moments(contour)
#         cX = int(M["m10"] / M["m00"])
#         cY = int(M["m01"] / M["m00"])
#         cv2.circle(img, (cX, cY), 6, (0, 0, 0), -1)
#         cv2.putText(img, 'center', (cX-20, cY+20), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0,0,0))
#
#
#         # ---- Circle detection & radius ----
#         (x, y), radius = cv2.minEnclosingCircle(contour)
#         radius = int(radius)
#
#         # Measure how circular the contour is
#         area = cv2.contourArea(contour)
#         circle_area = np.pi * (radius ** 2)
#         circularity = area / circle_area
#         # If close enough to a circle (tune the threshold as needed)
#         if 0.8 < circularity < 1.2:
#             circle_radius_pixels = radius  # <-- store pixel radius
#             print(f"Circle detected at ({cX}, {cY}) with radius {circle_radius_pixels}px")
#             cv2.circle(img, (int(x), int(y)), circle_radius_pixels, (255, 0, 0), 2)
#
#     cv2.imshow('shapes', img)
#     cv2.waitKey(0)
