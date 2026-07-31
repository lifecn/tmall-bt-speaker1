#!/usr/bin/env python3
"""Tmall BT Speaker 桥服务（宿主机侧）。

提供 HTTP 接口，让 HA 集成 tmall_speaker 远程指挥：
  GET  /status                 -> 连接/配对/音频通道状态
  POST /pair    {mac}          -> 触发蓝牙配对（需设备处于配对模式）
  POST /connect {mac}          -> 连接已配对设备
  POST /disconnect {mac}       -> 断开
  POST /play    {url|media_id} -> 下载音频并用 PulseAudio 推到蓝牙音箱
"""
import os
import sys
import json
import subprocess
import tempfile
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

PORT = int(os.environ.get("PORT", "8099"))
DEFAULT_MAC = os.environ.get("MAC", "40:2A:8F:7A:1B:51")


def _run(cmd, timeout=40):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def bt_info(mac):
    try:
        r = _run(["bluetoothctl", "info", mac], timeout=10)
        return r.stdout
    except Exception:
        return ""


def bt_connected(mac):
    return "Connected: yes" in bt_info(mac)


def bt_paired(mac):
    return "Paired: yes" in bt_info(mac)


def bt_sink():
    """返回当前蓝牙 A2DP sink 名称，没有则返回 None。"""
    try:
        out = _run(["pactl", "list", "short", "sinks"], timeout=10).stdout
        for line in out.splitlines():
            if "bluez" in line or "a2dp" in line:
                return line.split()[1]
    except Exception:
        pass
    return None


def bt_pair(mac):
    r = _run(["timeout", "30", "bluetoothctl", "pair", mac], timeout=35)
    if r.returncode != 0:
        raise RuntimeError("配对失败：请确认天猫精灵已进入配对模式（对它说'蓝牙配对'）")
    _run(["bluetoothctl", "trust", mac], timeout=10)
    return True


def bt_connect(mac):
    _run(["bluetoothctl", "trust", mac], timeout=10)
    r = _run(["timeout", "20", "bluetoothctl", "connect", mac], timeout=25)
    if r.returncode != 0 or not bt_connected(mac):
        raise RuntimeError("连接失败：设备可能未开机/未进入配对或超出范围")
    return True


def bt_disconnect(mac):
    _run(["bluetoothctl", "disconnect", mac], timeout=15)
    return True


def play_url(url):
    sink = bt_sink()
    if not sink:
        raise RuntimeError("未找到蓝牙音频通道：请先连接天猫精灵")
    fd, path = tempfile.mkstemp(suffix=".dl")
    os.close(fd)
    try:
        urllib.request.urlretrieve(url, path)
        # 优先用 ffmpeg 转成 wav 喂给 paplay，兼容 mp3/opus/m4a
        ffmpeg = subprocess.run(
            ["ffmpeg", "-y", "-i", path, "-f", "wav", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120,
        )
        if ffmpeg.returncode == 0 and ffmpeg.stdout:
            pa = subprocess.run(
                ["paplay", "--device", sink, "--file-format=wav", "-"],
                input=ffmpeg.stdout, timeout=180,
            )
            if pa.returncode == 0:
                return True
        # 回退：直接 paplay（仅 wav/pcm）
        subprocess.run(["paplay", "--device", sink, path], timeout=180, check=True)
        return True
    finally:
        try:
            os.remove(path)
        except Exception:
            pass


class Handler(BaseHTTPRequestHandler):
    def _out(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

    def do_GET(self):
        if urlparse(self.path).path == "/status":
            mac = DEFAULT_MAC
            self._out({
                "mac": mac,
                "paired": bt_paired(mac),
                "connected": bt_connected(mac),
                "sink": bt_sink(),
            })
        else:
            self._out({"error": "not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length) if length else b""
        try:
            data = json.loads(raw) if raw else {}
        except Exception:
            data = {}
        path = urlparse(self.path).path
        mac = data.get("mac") or DEFAULT_MAC
        try:
            if path == "/pair":
                bt_pair(mac)
                self._out({"ok": True, "paired": bt_paired(mac), "connected": bt_connected(mac)})
            elif path == "/connect":
                bt_connect(mac)
                self._out({"ok": True, "connected": bt_connected(mac), "sink": bt_sink()})
            elif path == "/disconnect":
                bt_disconnect(mac)
                self._out({"ok": True, "connected": bt_connected(mac)})
            elif path == "/play":
                url = data.get("url") or data.get("media_id")
                if not url:
                    self._out({"error": "url required"}, 400)
                    return
                play_url(url)
                self._out({"ok": True})
            else:
                self._out({"error": "not found"}, 404)
        except Exception as e:
            self._out({"error": str(e)}, 500)


if __name__ == "__main__":
    sys.stdout.write(f"tmall_bt bridge on :{PORT}\n")
    sys.stdout.flush()
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
