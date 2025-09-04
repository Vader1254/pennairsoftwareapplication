import sys
if sys.prefix == '/Users/thoughtworks/.local/share/mamba/envs/ros_env':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/Users/thoughtworks/ros2_ws/install/shape_detection'
