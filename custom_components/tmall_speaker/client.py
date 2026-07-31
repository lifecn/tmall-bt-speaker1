"""与宿主机侧 bridge.py 通信的异步客户端。"""
import async_timeout

from homeassistant.helpers.aiohttp_client import async_get_clientsession

TIMEOUT = 15


class TmallBridge:
    """封装对 tmall_bt_speaker 配套插件 HTTP 桥的调用。"""

    def __init__(self, hass, host, port, mac):
        self.hass = hass
        self.base = f"http://{host}:{port}"
        self.mac = mac
        self.session = async_get_clientsession(hass)

    async def _req(self, method, path, json_data=None):
        url = f"{self.base}{path}"
        try:
            async with async_timeout.timeout(TIMEOUT):
                async with self.session.request(method, url, json=json_data) as resp:
                    text = await resp.text()
                    try:
                        return resp.status, json.loads(text)
                    except Exception:
                        return resp.status, {"raw": text}
        except Exception as e:  # 网络不可达等
            return 0, {"error": str(e)}

    async def status(self):
        return await self._req("GET", "/status")

    async def pair(self):
        return await self._req("POST", "/pair", {"mac": self.mac})

    async def connect(self):
        return await self._req("POST", "/connect", {"mac": self.mac})

    async def disconnect(self):
        return await self._req("POST", "/disconnect", {"mac": self.mac})

    async def play(self, url):
        return await self._req("POST", "/play", {"url": url})
