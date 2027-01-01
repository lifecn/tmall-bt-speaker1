#!/usr/bin/env bash
# Tmall BT Speaker 配套插件启动脚本
# 关键：蓝牙适配器是独占设备，绝不在容器内再起 bluetoothd，
#       统一复用宿主机 BlueZ（通过挂载的 /var/run/dbus D-Bus）。
#       仅在本容器内隔离运行 PulseAudio，避免与 HA 自带的 hassio_audio 冲突。
set -e

PORT="${PORT:-8099}"
OPTS=/data/options.json
MAC=$(python3 -c "import json;print(json.load(open('$OPTS')).get('mac',''))" 2>/dev/null || echo "40:2A:8F:7A:1B:51")
AUTO_CONNECT=$(python3 -c "import json;print(str(json.load(open('$OPTS')).get('auto_connect', True)).lower())" 2>/dev/null || echo "true")
echo "[tmall_bt] options: mac=$MAC auto_connect=$AUTO_CONNECT"

echo "[tmall_bt] using host BlueZ via D-Bus (/var/run/dbus)"
if [ ! -S /var/run/dbus/system_bus_socket ]; then
  echo "[tmall_bt][warn] host D-Bus socket not found; bluetoothctl will not work"
fi

echo "[tmall_bt] starting PulseAudio (isolated, in-container)"
if ! pgrep -x pulseaudio >/dev/null 2>&1; then
  pulseaudio --system --exit-idle-time=-1 --log-target=syslog --disallow-exit &
  sleep 3
fi

# 让已连接的蓝牙设备自动成为 A2DP 音频通道
pactl load-module module-bluetooth-discover 2>/dev/null || true
pactl load-module module-native-protocol-unix 2>/dev/null || true

# 若已配对且开启自动连接，则尝试连上
if [ "$AUTO_CONNECT" = "true" ] && [ -n "$MAC" ]; then
  echo "[tmall_bt] trusting + connecting $MAC"
  bluetoothctl trust "$MAC" >/dev/null 2>&1 || true
  bluetoothctl connect "$MAC" >/dev/null 2>&1 || true
fi

echo "[tmall_bt] HTTP bridge listening on :$PORT"
PORT="$PORT" MAC="$MAC" exec python3 /usr/local/bin/bridge.py
