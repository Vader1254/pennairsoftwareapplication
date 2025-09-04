import cv2
import numpy as np

# import the shape_detection function from part1
from part1 import shape_detection

# function to convert 2D pixel to 3D world coordinate from camera POV
def pixel_to_3d(u, v, r_px, real_radius_in=10.0):
    # camera's intrinsic matrix
    K = np.array([[2564.3186869, 0, 0],
              [0, 2569.70273111, 0],
              [0, 0, 1]])

    # extract focal lengths
    fx = K[0, 0]
    fy = K[1, 1]

    # estimate coordinates using pinhole model (formulae taken from link provided in challenge GDoc)
    Z = fx * (real_radius_in / r_px)
    X = u * Z / fx
    Y = v * Z / fy

    return X, Y, Z

if __name__ == "__main__":
    # opencv's method to read the video file
    cap = cv2.VideoCapture("PennAir 2024 App Dynamic.mp4")

    while cap.isOpened():
        # read's the video frame by frame
        ret, frame = cap.read()
        if not ret:
            break

        # run the shape_detection function to identify the contours
        large_contours, processed_img = shape_detection(frame)

        # iterate over every contour
        for contour in large_contours:
            if len(cv2.approxPolyDP(contour, 0.001 * cv2.arcLength(contour, True), True)) > 100:
                # draw the contour on the original image
                cv2.drawContours(frame, [contour], 0, (0, 0, 0), 3)

                # use opencv's moments to calculate the 'centroid' as the center
                M = cv2.moments(contour)
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])

                # mark the center of the circle
                cv2.circle(frame, (cX, cY), 6, (0, 0, 0), -1)

                # try to fit the contour into a circle and find the center and radius
                (x, y), radius = cv2.minEnclosingCircle(contour)

                # convert radius to an integer
                radius = int(radius)

                # check whether contour is circular based on area comparison
                area = cv2.contourArea(contour)
                circle_area = np.pi * (radius ** 2)
                circularity = area / circle_area

                # if close enough to a circle, then store in circle_radius_pixels variable
                circle_radius_pixels = 100
                if 0.8 < circularity < 1.2:
                    circle_radius_pixels = radius + 8  # <-- store pixel radius

                # accordingly convert pixel coordinates to 3D coordinates using function defined above
                coords_3d = pixel_to_3d(cX, cY, circle_radius_pixels)

                # calculate width and height of the center's coordinates to then draw a white box behind them to make them readable
                (text_w, text_h), _ = cv2.getTextSize(f'{np.round(coords_3d)}',
                                          cv2.FONT_HERSHEY_SIMPLEX, 1, 2)
                cv2.rectangle(frame, (cX-100, cY+90),(cX-100+text_w, cY+90-text_h*2), (255,255,255), -1)

                # write the 3D coordinates of the center
                cv2.putText(frame, f'{np.round(coords_3d)}', (cX-100, cY+80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), thickness=3)


        cv2.imshow("Shape Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
