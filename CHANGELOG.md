# Changelog

## [0.1.0] - 2026-09

### Added

- tmall_bt_speaker add-on：天猫精灵蓝牙桥接（复用宿主 BlueZ via D-Bus，隔离 PulseAudio）
- tmall_speaker integration：媒体播放器 / 通知服务，config_flow 不因桥接不可达而阻塞
- fix: 移除不存在的 bluez-plugins（add-on Dockerfile）
