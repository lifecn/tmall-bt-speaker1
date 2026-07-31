"""tmall_speaker 集成入口。"""
from .client import TmallBridge
from .const import CONF_HOST, CONF_MAC, CONF_PORT, DOMAIN


async def async_setup_entry(hass, entry):
    host = entry.data[CONF_HOST]
    port = entry.data[CONF_PORT]
    mac = entry.data[CONF_MAC]
    bridge = TmallBridge(hass, host, port, mac)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = bridge

    await hass.config_entries.async_forward_entry_setups(
        entry, ["media_player", "notify"]
    )
    return True


async def async_unload_entry(hass, entry):
    unload_mp = await hass.config_entries.async_forward_entry_unload(entry, "media_player")
    unload_nt = await hass.config_entries.async_forward_entry_unload(entry, "notify")
    hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_mp and unload_nt
