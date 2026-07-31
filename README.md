# Tmall BT Speaker（天猫精灵蓝牙出声）

让 Home Assistant 通过蓝牙把 **音频 / TTS 播报** 推到天猫精灵（方糖 / IN糖 等）出声。

## 架构

HA（容器）本身没有蓝牙音频能力，所以分两部分：

| 组件 | 作用 |
|---|---|
| **配套插件 `tmall_bt_speaker`**（宿主机侧） | 跑在黑豹宿主机上，管理蓝牙配对/连接、起 PulseAudio 蓝牙 A2DP 通道、开本地 HTTP 桥 |
| **HA 集成 `tmall_speaker`**（HA 侧） | 在 HA 里提供「连接 / 配对 / 断开」按钮、一个 `media_player` 实体、一个 TTS `notify` 实体 |

## 安装

### 1. 安装配套插件
- HA → 设置 → 加载项 → 加载项商店 → 右上角 ⋮ → **仓库** → 添加 `https://github.com/C3H3-AI/tmall-bt-speaker`
- 找到 **Tmall BT Speaker** → 安装 → 启动（默认已勾选开机启动）
- 选项里 `mac` 填天猫精灵蓝牙 MAC（默认 `40:2A:8F:7A:1B:51`）

### 2. 安装 HA 集成
- 同仓库已含 `custom_components/tmall_speaker`，可用 HACS 安装，或手动把 `custom_components/tmall_speaker` 放到 `/config/custom_components/`
- 设置 → 设备与服务 → 添加集成 → 搜 **Tmall Speaker** → 输入 MAC 与桥地址（默认 `tmall_bt_speaker:8099`）

### 3. 配对（唯一需要你动手的一步）
蓝牙协议规定被连设备必须进入配对模式，远程无法代点：
- 对天猫精灵说：**「天猫精灵，蓝牙配对」**（约 1–2 分钟窗口）
- 然后在 HA 里点 `media_player.tmall_speaker` 的**配对**（或调用服务 `tmall_speaker.pair`）
- 配对成功后以后会自动连接，无需重复

## 使用

- **播放媒体**：`media_player.play_media` 指向任意音频 URL（mp3/wav…）
- **TTS 播报**：调用 `notify.tmall_speaker` 发文本（需 HA 已配置 TTS 集成，如 edge-tts）
- **连接管理**：实体自带连接/断开；亦可调用 `tmall_speaker.connect` / `disconnect` / `pair`

## 说明
- 音频通道依赖宿主机 PulseAudio，由插件自动拉起。
- 仅支持蓝牙 A2DP 单向播放（HA → 天猫精灵），不能反向采集。
