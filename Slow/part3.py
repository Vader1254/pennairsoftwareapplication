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
    threshold = 2.3
    processed_img = np.where((d_right < threshold) | (d_down < threshold), 255, 0).astype(np.uint8)

    # blur to remove the noise in the background
    threshold_inv_blur = cv2.GaussianBlur(processed_img, (11,11), 10)

    # a binary threshold to make the background and foreground definitively black and white respectively
    _, processed_img = cv2.threshold(threshold_inv_blur, 185, 255, cv2.THRESH_BINARY)

    # opencv's function to calculate the contours
    contours, _ = cv2.findContours(processed_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # some of the background noise remains and gets calculated as contours
    # so taking only contours which enclose area greater than a threshold gives us the shapes
    large_contours = []
    min_area_threshold = 10000
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > min_area_threshold:
            large_contours.append(contour)

    return large_contours, processed_img

if __name__ == "__main__":
    # opencv's method to read the video file
    cap = cv2.VideoCapture("PennAir 2024 App Dynamic Hard.mp4")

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
        for i, contour in enumerate(large_contours):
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
