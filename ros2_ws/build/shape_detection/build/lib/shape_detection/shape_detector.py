import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
import numpy as np

class ShapeDetector(Node):
    def __init__(self):
        super().__init__('shape_detector')
        self.subscription = self.create_subscription(
            Image,
            'video_frames',
            self.listener_callback,
            10)
        self.publisher_ = self.create_publisher(String, 'shape_detections', 10)
        self.bridge = CvBridge()


    def pixel_to_3d(self, u, v, r_px, real_radius_in=10.0):

        K = np.array([[2564.3186869, 0, 0],
                [0, 2569.70273111, 0],
                [0, 0, 1]])
        
        fx = K[0, 0]
        fy = K[1, 1]
        cx = K[0, 2]
        cy = K[1, 2]
        
        Z = (fx * real_radius_in) / r_px

        X = (u - cx) * Z / fx
        Y = (v - cy) * Z / fy

        return X, Y, Z

    def shape_detection_algo(self, img):
        grayscale = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        threshold = cv2.adaptiveThreshold(grayscale,255,cv2.ADAPTIVE_THRESH_MEAN_C,\
                    cv2.THRESH_BINARY,11,0)

        threshold_inv = cv2.bitwise_not(threshold)

        threshold_inv_blur = cv2.GaussianBlur(threshold_inv, (31,31), 0)

        _, new_img = cv2.threshold(threshold_inv_blur, 150, 255, cv2.THRESH_BINARY)

        contours, _ = cv2.findContours(new_img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        large_contours = []
        min_area_threshold = 1000
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > min_area_threshold:
                large_contours.append(contour)
        return large_contours, new_img


    def detect_shapes(self, frame):
        detections = []

        large_contours, processed_img = self.shape_detection_algo(frame)

        for contour in large_contours:
            M = cv2.moments(contour)
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])
            cv2.circle(frame, (cX, cY), 6, (0, 0, 0), -1)


            # ---- Circle detection & radius ----
            (x, y), radius = cv2.minEnclosingCircle(contour)
            radius = int(radius)

            # Measure how circular the contour is
            area = cv2.contourArea(contour)
            circle_area = np.pi * (radius ** 2)
            circularity = area / circle_area
            # If close enough to a circle (tune the threshold as needed)
            circle_radius_pixels = 100
            if 0.8 < circularity < 1.2:
                circle_radius_pixels = radius + 8  # <-- store pixel radius

            coords_3d = self.pixel_to_3d(cX, cY, circle_radius_pixels)

            detections.append({"position": (np.round(coords_3d)), "outline_points": contour.tolist()})
            
        self.get_logger().info(str(len(detections)))

    

    def listener_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        detections = self.detect_shapes(frame)
        out_msg = String()
        out_msg.data = str(detections)
        self.publisher_.publish(out_msg)

def main(args=None):
    rclpy.init(args=args)
    node = ShapeDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
