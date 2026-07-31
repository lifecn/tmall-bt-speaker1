#!/usr/bin/env bash
# Tmall BT Speaker 配套插件启动脚本
# 负责：启动 dbus / bluetoothd / PulseAudio(带蓝牙模块) / HTTP 桥
set -e

PORT="${PORT:-8099}"
MAC="${mac:-40:2A:8F:7A:1B:51}"
AUTO_CONNECT="${auto_connect:-true}"

echo "[tmall_bt] starting dbus"
mkdir -p /run/dbus
if ! pgrep -x dbus-daemon >/dev/null 2>&1; then
  dbus-daemon --system --fork
fi

echo "[tmall_bt] starting bluetoothd"
if ! pgrep -x bluetoothd >/dev/null 2>&1; then
  bluetoothd --compat --noplugin=sap --experimental &
  sleep 2
fi

echo "[tmall_bt] starting PulseAudio (system)"
if ! pgrep -x pulseaudio >/dev/null 2>&1; then
  pulseaudio --system --discover --exit-idle-time=-1 --log-target=syslog &
  sleep 2
fi

# 加载蓝牙音频发现模块（让天猫精灵连上后自动成为 A2DP sink）
pactl load-module module-bluetooth-discover 2>/dev/null || true
pactl load-module module-native-protocol-unix 2>/dev/null || true

# 若设备已配对且开启 auto_connect，则尝试自动连接
if [ "$AUTO_CONNECT" = "true" ] && [ -n "$MAC" ]; then
  echo "[tmall_bt] trusting + connecting $MAC"
  bluetoothctl trust "$MAC" >/dev/null 2>&1 || true
  bluetoothctl connect "$MAC" >/dev/null 2>&1 || true
fi

echo "[tmall_bt] HTTP bridge listening on :$PORT"
PORT="$PORT" MAC="$MAC" exec python3 /usr/local/bin/bridge.py
