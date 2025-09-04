import sys
if sys.prefix == '/Library/Frameworks/Python.framework/Versions/3.12':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/Users/thoughtworks/ros2_ws/install/my_package'
