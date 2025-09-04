import cv2
import numpy as np
from matplotlib import pyplot as plt

prev_lab = None

def shape_detection(img, prev_lab=None, prev_processed=None, threshold=2.5, min_area_threshold=1000):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2Lab).astype(np.int16)

    if prev_lab is not None:
        # find pixels that changed significantly
        diff = np.linalg.norm(lab - prev_lab, axis=2)
        mask_changed = diff > 5  # adjustable sensitivity
    else:
        mask_changed = np.ones(lab.shape[:2], dtype=bool)

    d_right = np.zeros(lab.shape[:2], dtype=np.float32)
    d_down  = np.zeros(lab.shape[:2], dtype=np.float32)

    # right differences (only where changed)
    d_right[:, :-1][mask_changed[:, :-1]] = np.linalg.norm(
        lab[:, :-1][mask_changed[:, :-1]] -
        lab[:, 1:][mask_changed[:, :-1]], axis=1
    )

    # down differences
    d_down[:-1, :][mask_changed[:-1, :]] = np.linalg.norm(
        lab[:-1, :][mask_changed[:-1, :]] -
        lab[1:, :][mask_changed[:-1, :]], axis=1
    )

    if prev_processed is not None:
        # THIS SECTION TAKES A LOT OF TIME
        processed_img = prev_processed.copy()
        cond = (d_right < threshold) | (d_down < threshold)
        processed_img[mask_changed] = np.where(cond[mask_changed], 255, 0).astype(np.uint8)
    else:
        processed_img = np.where(((d_right < threshold) | (d_down < threshold)), 255, 0).astype(np.uint8)

    cv2.imshow("processed_img", processed_img)

    contours, _ = cv2.findContours(processed_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    large_contours = [contour for contour in contours if cv2.contourArea(contour) > min_area_threshold]

    for contour in large_contours:
        cv2.drawContours(img, [contour], -1, (0, 0, 0), 3)
        M = cv2.moments(contour)
        cX = int(M["m10"] / M["m00"])
        cY = int(M["m01"] / M["m00"])
        cv2.circle(img, (cX, cY), 6, (0, 0, 0), -1)
        cv2.putText(img, 'center', (cX-40, cY+30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), thickness=3)
        (text_w, text_h), _ = cv2.getTextSize(f'{np.round([cX, cY])}',
                                  cv2.FONT_HERSHEY_SIMPLEX, 1, 2)
        cv2.rectangle(img, (cX-100, cY+90),(cX-100+text_w, cY+90-text_h*2), (255,255,255), -1)
        cv2.putText(img, f'{np.round([cX, cY])}', (cX-100, cY+80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,0), thickness=3)

    return large_contours, img, lab, processed_img


prev_lab = None
prev_processed = None
if __name__ == "__main__":
    cap = cv2.VideoCapture("PennAir 2024 App Dynamic.mp4")
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        print("new frame")
        large_contours, processed_img, prev_lab, prev_processed = shape_detection(frame, prev_lab, prev_processed)
        cv2.imshow("processed", processed_img)
        print("new frame analysed")

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
