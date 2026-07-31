"""天猫精灵 TTS 播报通知实体。"""
from homeassistant.components import tts
from homeassistant.components.notify import NotifyDeviceClass, NotifyEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import DeviceInfo

from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    bridge = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([TmallNotifyEntity(entry, bridge)])


class TmallNotifyEntity(NotifyEntity):
    _attr_has_entity_name = True
    _attr_name = "天猫精灵播报"
    _attr_device_class = NotifyDeviceClass.SPEECH

    def __init__(self, entry, bridge):
        self._entry = entry
        self._bridge = bridge
        self._attr_unique_id = f"{entry.entry_id}_notify"

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry.entry_id)},
            name="天猫精灵蓝牙音箱",
            manufacturer="Alibaba",
            model="Tmall Genie",
        )

    async def async_send_message(self, message, **kwargs):
        # 用 HA 的 TTS 引擎把文本合成语音，再把音频 URL 推给天猫精灵
        try:
            result = await tts.async_tts(self.hass, message=message)
        except Exception as e:
            raise HomeAssistantError(
                f"TTS 合成失败，请确认已安装并配置 TTS 集成（如 edge-tts）：{e}"
            ) from e

        url = result["url"]
        if url.startswith("/"):
            base = self.hass.config.internal_url or self.hass.config.external_url
            if base:
                url = base.rstrip("/") + url

        code, data = await self._bridge.play(url)
        if code != 200:
            raise HomeAssistantError(str(data.get("error", "播放失败")))
