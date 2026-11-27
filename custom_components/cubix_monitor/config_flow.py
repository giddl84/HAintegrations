"""Config flow for ECO-WORTHY Cubix Monitor."""

import re
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST, CONF_PORT

from .const import (
    DOMAIN,
    CONF_USERNAME,
    CONF_PASSWORD,
    CONF_DEVICE_ID,
    DEFAULT_HOST,
    DEFAULT_PORT,
    DEFAULT_DEVICE_ID,
)


class CubixMonitorConfigFlow(
    config_entries.ConfigFlow,
    domain=DOMAIN,
):
    """Handle configuration."""

    VERSION = 1

    async def async_step_import(self, user_input):
        """Handle configuration.yaml import."""

        device_id = user_input[CONF_DEVICE_ID].strip().upper()

        if not re.fullmatch(r"[A-F0-9]{12}", device_id):
            return self.async_abort(reason="invalid_device_id")

        await self.async_set_unique_id(device_id)
        self._abort_if_unique_id_configured()

        user_input[CONF_DEVICE_ID] = device_id

        return self.async_create_entry(
            title=f"ECO-WORTHY Cubix {device_id}",
            data=user_input,
        )

    async def async_step_user(self, user_input=None):
        """Handle manual configuration."""

        errors = {}

        if user_input is not None:
            device_id = user_input[CONF_DEVICE_ID].strip().upper()

            if not re.fullmatch(r"[A-F0-9]{12}", device_id):
                errors["base"] = "invalid_device_id"
            else:
                await self.async_set_unique_id(device_id)
                self._abort_if_unique_id_configured()

                user_input[CONF_DEVICE_ID] = device_id

                return self.async_create_entry(
                    title=f"ECO-WORTHY Cubix {device_id}",
                    data=user_input,
                )

        schema = vol.Schema({
            vol.Required(
                CONF_HOST,
                default=DEFAULT_HOST,
            ): str,

            vol.Required(
                CONF_PORT,
                default=DEFAULT_PORT,
            ): vol.All(
                vol.Coerce(int),
                vol.Range(min=1, max=65535),
            ),

            vol.Optional(
                CONF_USERNAME,
                default="",
            ): str,

            vol.Optional(
                CONF_PASSWORD,
                default="",
            ): str,

            vol.Required(
                CONF_DEVICE_ID,
                default=DEFAULT_DEVICE_ID,
            ): str,
        })

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )