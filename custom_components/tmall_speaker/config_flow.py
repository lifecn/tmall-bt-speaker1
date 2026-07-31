"""配置流：输入天猫精灵 MAC 与桥服务地址。"""
import voluptuous as vol

from homeassistant import config_entries

from .client import TmallBridge
from .const import (
    CONF_HOST,
    CONF_MAC,
    CONF_PORT,
    DEFAULT_HOST,
    DEFAULT_PORT,
    DOMAIN,
)


class TmallConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            # 软校验：能连上桥最好；连不上也允许用户先建配置（插件可能还没装）
            bridge = TmallBridge(
                self.hass,
                user_input[CONF_HOST],
                user_input[CONF_PORT],
                user_input[CONF_MAC],
            )
            code, _ = await bridge.status()
            if code == 0:
                errors["base"] = "cannot_reach_bridge"
                return self.async_show_form(
                    step_id="user",
                    data_schema=self._schema(user_input),
                    errors=errors,
                )
            return self.async_create_entry(title="天猫精灵蓝牙", data=user_input)

        return self.async_show_form(
            step_id="user", data_schema=self._schema(), errors=errors
        )

    def _schema(self, defaults=None):
        defaults = defaults or {}
        return vol.Schema(
            {
                vol.Required(
                    CONF_MAC, default=defaults.get(CONF_MAC, "40:2A:8F:7A:1B:51")
                ): str,
                vol.Required(
                    CONF_HOST, default=defaults.get(CONF_HOST, DEFAULT_HOST)
                ): str,
                vol.Required(
                    CONF_PORT, default=defaults.get(CONF_PORT, DEFAULT_PORT)
                ): int,
            }
        )
