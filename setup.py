import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'ur5_vision_control'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='student',
    maintainer_email='student@todo.todo',
    description='Sterowanie robotem UR5 za pomoca klikniec w oknie kamery',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'camera_node = ur5_vision_control.camera_node:main',
            'ur5_controller_node = ur5_vision_control.ur5_controller_node:main',
        ],
    },
)
