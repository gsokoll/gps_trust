#!/usr/bin/env bash
#
# valgrind_test.sh - Start GPS Trust components with valgrind on gps_trust_node
#
# Usage: sudo -u gpstrust ./scripts/valgrind_test.sh

set -eo pipefail

# Load environment
source /etc/gpstrust.env
source /opt/ros/jazzy/setup.bash
source "$UD_SETUP_BASH"
source "$GT_SETUP_BASH"

echo "=== Starting GPS Trust with Valgrind ==="
echo "NTRIP: $NTRIP_HOST:$NTRIP_PORT/$NTRIP_MOUNTPOINT (HTTPS: $USE_HTTPS)"
echo ""

# Cleanup function
cleanup() {
    echo ""
    echo "=== Cleaning up ==="
    pkill -f "ros2 launch gps_trust ublox_gt_hpposllh_satellite" 2>/dev/null || true
    pkill -f "ros2 launch ublox_dgnss ntrip_client" 2>/dev/null || true
    pkill -f component_container 2>/dev/null || true
    echo "Done"
}
trap cleanup EXIT

# 1. Start satellite/ublox driver
echo "Starting ublox_dgnss satellite driver..."
ros2 launch gps_trust ublox_gt_hpposllh_satellite.launch.py &
SATELLITE_PID=$!
sleep 5

# 2. Start NTRIP client
echo "Starting NTRIP client..."
ros2 launch ublox_dgnss ntrip_client.launch.py \
    use_https:=$USE_HTTPS \
    host:=$NTRIP_HOST \
    port:=$NTRIP_PORT \
    username:=$NTRIP_USERNAME \
    password:=$NTRIP_PASSWORD \
    mountpoint:=$NTRIP_MOUNTPOINT &
NTRIP_PID=$!
sleep 5

# 3. Check if data is flowing
echo "Checking for GPS data..."
if timeout 10 ros2 topic hz /ubx_nav_hp_pos_llh --window 3 2>/dev/null | grep -q "average rate"; then
    echo "GPS data is flowing!"
else
    echo "WARNING: GPS data may not be flowing yet, continuing anyway..."
fi

# 4. Start gps_trust_node with valgrind
echo ""
echo "=== Starting gps_trust_node with Valgrind ==="
echo "Let it run for 30-60 seconds, then press Ctrl+C to see leak report"
echo ""

valgrind --leak-check=full --show-leak-kinds=all \
    ros2 launch gps_trust gps_trust.launch.py \
    GPS_TRUST_DEVICE_API_KEY:=$GPS_TRUST_DEVICE_API_KEY
