""" Launch gps_trust_node with ublox_dgnss node for ZED-F9R """
import launch
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, TextSubstitution, EnvironmentVariable
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode


def generate_launch_description():
    """Generate launch description for gps_trust_node with ublox_dgnss."""

    # GPS Trust arguments
    gps_trust_api_url_arg = DeclareLaunchArgument(
        "GPS_TRUST_API_URL", default_value=TextSubstitution(text="https://gtapi.aussierobots.com.au/gps-trust-api")
    )
    gps_trust_device_api_key_arg = DeclareLaunchArgument(
        "GPS_TRUST_DEVICE_API_KEY", default_value=EnvironmentVariable(name="GPS_TRUST_DEVICE_API_KEY", default_value="no_api_key")
    )
    log_level_arg = DeclareLaunchArgument(
        "log_level", default_value=TextSubstitution(text="INFO")
    )
    
    # uBlox DGNSS arguments
    port_arg = DeclareLaunchArgument(
        "port", default_value=TextSubstitution(text="/dev/ttyACM0"),
        description="Serial port for uBlox device (e.g., /dev/ttyACM0 on Linux or COM3 on Windows)"
    )
    baudrate_arg = DeclareLaunchArgument(
        "baudrate", default_value=TextSubstitution(text="38400"),
        description="Baudrate for the serial connection"
    )
    
    # Parameters for GPS Trust node
    gps_trust_params = [{
        'GPS_TRUST_API_URL': LaunchConfiguration('GPS_TRUST_API_URL'),
        'GPS_TRUST_DEVICE_API_KEY': LaunchConfiguration('GPS_TRUST_DEVICE_API_KEY'),
        'log_level': LaunchConfiguration('log_level'),
    }]

    # Parameters for uBlox DGNSS node
    ublox_params = [{
        'port': LaunchConfiguration('port'),
        'baudrate': LaunchConfiguration('baudrate'),
        'frame_id': 'gps',
        'device_in': 'ubx',
        'device_out': 'ubx',
        'dynamic_model': 'portable',
        'fix_mode': '3d',
        'dr_limit': 0,
        'nav_rate': 1,
        'nmea_rate': 1,
        'meas_rate': 100,
    }]

    # Launch uBlox DGNSS node directly
    ublox_node = Node(
        package='ublox_dgnss',
        executable='ublox_dgnss_node',
        name='ublox_dgnss',
        parameters=ublox_params,
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
    )

    # GPS Trust container
    container = ComposableNodeContainer(
        name='gps_trust_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        composable_node_descriptions=[
            ComposableNode(
                package='gps_trust_node',
                plugin='gps_trust::GPSTrustNode',
                name='gps_trust',
                parameters=gps_trust_params
            )
        ]
    )

    return launch.LaunchDescription([
        # Arguments
        gps_trust_api_url_arg,
        gps_trust_device_api_key_arg,
        log_level_arg,
        port_arg,
        baudrate_arg,
        
        # Nodes
        ublox_node,
        container
    ])
