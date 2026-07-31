"""天猫精灵媒体播放器实体。"""
from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity import DeviceInfo

from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    bridge = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([TmallSpeakerEntity(entry, bridge)])


class TmallSpeakerEntity(MediaPlayerEntity):
    _attr_has_entity_name = True
    _attr_name = "天猫精灵"
    _attr_supported_features = MediaPlayerEntityFeature.PLAY_MEDIA

    def __init__(self, entry, bridge):
        self._entry = entry
        self._bridge = bridge
        self._attr_unique_id = f"{entry.entry_id}_speaker"
        self._connected = False
        self._sink = None

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry.entry_id)},
            name="天猫精灵蓝牙音箱",
            manufacturer="Alibaba",
            model="Tmall Genie",
        )

    @property
    def state(self):
        if self._connected:
            return MediaPlayerState.PLAYING
        return MediaPlayerState.IDLE

    async def async_update(self):
        data = await self._bridge.status()
        self._connected = bool(data.get("connected"))
        self._sink = data.get("sink")
        self._attr_available = True

    async def async_connect(self):
        code, _ = await self._bridge.connect()
        await self.async_update()

    async def async_disconnect(self):
        await self._bridge.disconnect()
        await self.async_update()

    async def async_pair(self):
        code, data = await self._bridge.pair()
        if code != 200:
            raise HomeAssistantError(str(data.get("error", "配对失败")))
        await self.async_update()

    async def async_play_media(self, media_type, media_id, **kwargs):
        if media_id.startswith("/"):
            base = self.hass.config.internal_url or self.hass.config.external_url
            if base:
                media_id = base.rstrip("/") + media_id
        code, data = await self._bridge.play(media_id)
        if code != 200:
            raise HomeAssistantError(str(data.get("error", "播放失败")))
