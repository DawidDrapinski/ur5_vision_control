from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    robot_ip_arg = DeclareLaunchArgument(
        'robot_ip',
        default_value='192.168.56.101',
        description='Adres IP robota UR5 lub symulatora URSim'
    )

    launch_rviz_arg = DeclareLaunchArgument(
        'launch_rviz',
        default_value='true',
        description='Uruchom RViz razem ze sterownikiem'
    )

    ur_driver_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('ur_robot_driver'),
                'launch',
                'ur_control.launch.py'
            ])
        ]),
        launch_arguments={
            'ur_type': 'ur5',
            'robot_ip': LaunchConfiguration('robot_ip'),
            'launch_rviz': LaunchConfiguration('launch_rviz'),
        }.items()
    )

    camera_node = Node(
        package='ur5_vision_control',
        executable='camera_node',
        name='camera_node',
        output='screen'
    )

    controller_node = Node(
        package='ur5_vision_control',
        executable='ur5_controller_node',
        name='ur5_controller_node',
        output='screen'
    )

    return LaunchDescription([
        robot_ip_arg,
        launch_rviz_arg,
        ur_driver_launch,
        camera_node,
        controller_node,
    ])
