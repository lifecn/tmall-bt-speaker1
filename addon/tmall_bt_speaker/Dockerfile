ARG BUILD_FROM=alpine:3.24
FROM ${BUILD_FROM}

# 安装蓝牙 + PulseAudio + 音频解码 + Python(HTTP 桥)
RUN apk add --no-cache \
    bluez \
    pulseaudio \
    pulseaudio-bluez \
    pulseaudio-utils \
    ffmpeg \
    python3 \
    dbus \
    bash

# 复制桥服务与启动脚本
COPY rootfs/usr/local/bin/bridge.py /usr/local/bin/bridge.py
COPY rootfs/usr/local/bin/run.sh /usr/local/bin/run.sh
RUN chmod +x /usr/local/bin/bridge.py /usr/local/bin/run.sh

EXPOSE 8099
CMD ["/usr/local/bin/run.sh"]
