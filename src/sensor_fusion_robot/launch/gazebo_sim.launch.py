import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument

def generate_launch_description():

    # Package paths
    gazebo_ros_pkg = FindPackageShare('gazebo_ros')
    pkg_share = FindPackageShare('sensor_fusion_robot')

      # Get RViz config file path
    rviz_config_file = PathJoinSubstitution([pkg_share, 'rviz', 'sensor_fusion_config.rviz'])

    # URDF/Xacro file
    urdf_file = PathJoinSubstitution([pkg_share, 'urdf', 'robot.urdf.xacro'])
    robot_description = Command(['xacro ', urdf_file])

    use_sim_time_arg = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='True',
        description='Flag to enable use_sim_time'
    )

    robot_localization_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_node',
        output='screen',
        parameters=[PathJoinSubstitution([pkg_share, 'config', 'ekf.yaml']), {'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )

    return LaunchDescription([
        use_sim_time_arg,
        # Launch Gazebo
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                PathJoinSubstitution([gazebo_ros_pkg, 'launch', 'gazebo.launch.py'])
            ),
            launch_arguments={'verbose': 'true'}.items()
        ),

        # Robot State Publisher for TFs
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{
                'use_sim_time': True,
                'robot_description': robot_description
            }],
            output='screen'
        ),

        # RViz node
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_file]
        ),

        # Spawn the robot **after 5 seconds** to ensure Gazebo is ready
        TimerAction(
            period=5.0,
            actions=[
                Node(
                    package='gazebo_ros',
                    executable='spawn_entity.py',
                    arguments=[
                        '-entity', 'fusion_bot',
                        '-topic', 'robot_description'
                    ],
                    output='screen'
                )
            ]
        ),

        robot_localization_node,
    ])
