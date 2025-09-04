from setuptools import find_packages, setup

package_name = 'shape_detection'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'rclpy', 'opencv-python', 'cv_bridge'],
    zip_safe=True,
    maintainer='keshav1304',
    maintainer_email='65016661+keshav1304@users.noreply.github.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'video_publisher = shape_detection.video_publisher:main',
            'shape_detector = shape_detection.shape_detector:main',
        ],
    },
)
