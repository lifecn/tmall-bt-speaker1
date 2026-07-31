"""配置流：输入天猫精灵 MAC 与桥服务地址。"""
import voluptuous as vol

from homeassistant import config_entries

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
        if user_input is not None:
            # 不卡连接：桥可能还没装，先建好配置，装完插件即可用
            return self.async_create_entry(title="天猫精灵蓝牙", data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_MAC, default="40:2A:8F:7A:1B:51"
                    ): str,
                    vol.Required(CONF_HOST, default=DEFAULT_HOST): str,
                    vol.Required(CONF_PORT, default=DEFAULT_PORT): int,
                }
            ),
        )
