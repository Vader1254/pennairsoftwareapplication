import cv2
import numpy as np

# import the shape_detection function from part1
from part1 import shape_detection

if __name__ == "__main__":
    # opencv's method to read the video file
    cap = cv2.VideoCapture("PennAir 2024 App Dynamic.mp4")

    while cap.isOpened():
        # read's the video frame by frame
        ret, frame = cap.read()
        if not ret:
            break

        # print statement to see program status
        print("new frame")

        # run the shape_detection function to identify the contours
        large_contours, processed_img = shape_detection(frame)

        # print statement to see program status
        print("new frame analysed")

        # iterate over every contour
        for contour in large_contours:
            # if-statement ensures you select only those contours which have a polygon approximation that is reasonable
            if len(cv2.approxPolyDP(contour, 0.001 * cv2.arcLength(contour, True), True)) > 100:

                # draw the contour on the original image
                cv2.drawContours(frame, [contour], 0, (0, 0, 0), 3)

                # use opencv's moments to calculate the 'centroid' as the center
                M = cv2.moments(contour)
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])

                # mark the center of the circle
                cv2.circle(frame, (cX, cY), 6, (0, 0, 0), -1)

                # calculate width and height of the center's coordinates to then draw a white box behind them to make them readable
                (text_w, text_h), _ = cv2.getTextSize(f'{np.round([cX, cY])}',
                                          cv2.FONT_HERSHEY_SIMPLEX, 1, 2)
                cv2.rectangle(frame, (cX-100, cY+90),(cX-100+text_w, cY+90-text_h*2), (255,255,255), -1)

                # write the coordinates of the center and the word center itself wherever the center is located
                cv2.putText(frame, 'center', (cX-40, cY+30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), thickness=3)
                cv2.putText(frame, f'{np.round([cX, cY])}', (cX-100, cY+80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), thickness=3)

        # show the updated image and wait for a key press to close the image
        cv2.imshow("Shape Detection", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    # close the video reading feed
    cap.release()
    cv2.destroyAllWindows()
