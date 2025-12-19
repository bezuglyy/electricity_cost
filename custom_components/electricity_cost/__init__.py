from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    DOMAIN,
    SERVICE_SET_TARIFFS, SERVICE_RELOAD_OPTIONS,
    SERVICE_RESET_MONTH, SERVICE_RESET_TODAY,
)
from .coordinator import ElectricityCoordinator

PLATFORMS = ["sensor"]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coord = ElectricityCoordinator(hass, entry)
    await coord.async_initialize()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coord
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    hass.services.async_register(DOMAIN, SERVICE_SET_TARIFFS, lambda call: coord.async_set_tariffs(call.data))
    hass.services.async_register(DOMAIN, SERVICE_RELOAD_OPTIONS, lambda call: coord.async_options_updated())
    hass.services.async_register(DOMAIN, SERVICE_RESET_TODAY, lambda call: coord.async_reset_today())
    hass.services.async_register(DOMAIN, SERVICE_RESET_MONTH, lambda call: coord.async_reset_month())

    entry.async_on_unload(entry.add_update_listener(async_update_listener))
    return True

async def async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    coord: ElectricityCoordinator = hass.data[DOMAIN][entry.entry_id]
    await coord.async_options_updated()

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return ok
