"""Config flow for Adzan Timer Switch."""

import logging
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_LATITUDE, CONF_LONGITUDE

from .const import (
    DOMAIN,
    CONF_SWITCH_ENTITY,
    CONF_LED_ON_BEFORE,
    CONF_LED_OFF_AFTER,
    DEFAULT_LED_ON_BEFORE,
    DEFAULT_LED_OFF_AFTER,
)

_LOGGER = logging.getLogger(__name__)


class MusholaTimerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        errors = {}

        if user_input is not None:
            return self.async_create_entry(
                title="Adzan Timer Switch",
                data={
                    CONF_SWITCH_ENTITY: user_input[CONF_SWITCH_ENTITY],
                    CONF_LED_ON_BEFORE: user_input.get(
                        CONF_LED_ON_BEFORE, DEFAULT_LED_ON_BEFORE
                    ),
                    CONF_LED_OFF_AFTER: user_input.get(
                        CONF_LED_OFF_AFTER, DEFAULT_LED_OFF_AFTER
                    ),
                    CONF_LATITUDE: user_input.get(
                        CONF_LATITUDE, self.hass.config.latitude
                    ),
                    CONF_LONGITUDE: user_input.get(
                        CONF_LONGITUDE, self.hass.config.longitude
                    ),
                },
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SWITCH_ENTITY): str,
                    vol.Optional(
                        CONF_LED_ON_BEFORE, default=DEFAULT_LED_ON_BEFORE
                    ): int,
                    vol.Optional(
                        CONF_LED_OFF_AFTER, default=DEFAULT_LED_OFF_AFTER
                    ): int,
                    vol.Optional(
                        CONF_LATITUDE, default=self.hass.config.latitude
                    ): float,
                    vol.Optional(
                        CONF_LONGITUDE, default=self.hass.config.longitude
                    ): float,
                }
            ),
            errors=errors,
        )
