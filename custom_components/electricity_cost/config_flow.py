from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import *

METER_OPTIONS = [
    {"value": METER_TWO, "label": "Двухтарифный (день/ночь)"},
    {"value": METER_THREE, "label": "Трёхтарифный (пик/полупик/ночь)"},
]

POWER_UNIT_OPTIONS = [
    {"value": POWER_UNIT_KW, "label": "кВт (sensor.state = kW)"},
    {"value": POWER_UNIT_W,  "label": "Вт (sensor.state = W)"},
]

def _num(default: float):
    return selector.NumberSelector(
        selector.NumberSelectorConfig(min=0, max=100, step=0.01, mode=selector.NumberSelectorMode.BOX)
    )

class ElectricityConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(
                title=user_input.get(CONF_NAME, "Стоимость электричества"),
                data={
                    CONF_PHASE_A: user_input[CONF_PHASE_A],
                    CONF_PHASE_B: user_input[CONF_PHASE_B],
                    CONF_PHASE_C: user_input[CONF_PHASE_C],
                },
                options={
                    CONF_METER_TYPE: user_input.get(CONF_METER_TYPE, METER_TWO),
                    CONF_POWER_UNIT: user_input.get(CONF_POWER_UNIT, DEFAULT_POWER_UNIT),
                    CONF_SAMPLE_INTERVAL: int(user_input.get(CONF_SAMPLE_INTERVAL, DEFAULT_SAMPLE_INTERVAL)),
                    # zone times
                    CONF_DAY_START: user_input.get(CONF_DAY_START, DEFAULT_DAY_START),
                    CONF_NIGHT_START: user_input.get(CONF_NIGHT_START, DEFAULT_NIGHT_START),
                    CONF_PEAK1_START: user_input.get(CONF_PEAK1_START, DEFAULT_PEAK1_START),
                    CONF_PEAK1_END: user_input.get(CONF_PEAK1_END, DEFAULT_PEAK1_END),
                    CONF_PEAK2_START: user_input.get(CONF_PEAK2_START, DEFAULT_PEAK2_START),
                    CONF_PEAK2_END: user_input.get(CONF_PEAK2_END, DEFAULT_PEAK2_END),
                    # manual tariffs (defaults 0.0)
                    CONF_T1_DAY: float(user_input.get(CONF_T1_DAY, DEFAULT_TARIFF)),
                    CONF_T1_NIGHT: float(user_input.get(CONF_T1_NIGHT, DEFAULT_TARIFF)),
                    CONF_T2_DAY: float(user_input.get(CONF_T2_DAY, DEFAULT_TARIFF)),
                    CONF_T2_NIGHT: float(user_input.get(CONF_T2_NIGHT, DEFAULT_TARIFF)),
                    CONF_T3_DAY: float(user_input.get(CONF_T3_DAY, DEFAULT_TARIFF)),
                    CONF_T3_NIGHT: float(user_input.get(CONF_T3_NIGHT, DEFAULT_TARIFF)),

                    CONF_T1_PEAK: float(user_input.get(CONF_T1_PEAK, DEFAULT_TARIFF)),
                    CONF_T1_HALFPEAK: float(user_input.get(CONF_T1_HALFPEAK, DEFAULT_TARIFF)),
                    CONF_T1_NIGHT_3: float(user_input.get(CONF_T1_NIGHT_3, DEFAULT_TARIFF)),
                    CONF_T2_PEAK: float(user_input.get(CONF_T2_PEAK, DEFAULT_TARIFF)),
                    CONF_T2_HALFPEAK: float(user_input.get(CONF_T2_HALFPEAK, DEFAULT_TARIFF)),
                    CONF_T2_NIGHT_3: float(user_input.get(CONF_T2_NIGHT_3, DEFAULT_TARIFF)),
                    CONF_T3_PEAK: float(user_input.get(CONF_T3_PEAK, DEFAULT_TARIFF)),
                    CONF_T3_HALFPEAK: float(user_input.get(CONF_T3_HALFPEAK, DEFAULT_TARIFF)),
                    CONF_T3_NIGHT_3: float(user_input.get(CONF_T3_NIGHT_3, DEFAULT_TARIFF)),
                },
            )

        schema = vol.Schema({
            vol.Optional(CONF_NAME, default="Стоимость электричества"): str,
            vol.Required(CONF_PHASE_A): selector.EntitySelector(selector.EntitySelectorConfig(domain=["sensor"])),
            vol.Required(CONF_PHASE_B): selector.EntitySelector(selector.EntitySelectorConfig(domain=["sensor"])),
            vol.Required(CONF_PHASE_C): selector.EntitySelector(selector.EntitySelectorConfig(domain=["sensor"])),
            vol.Optional(CONF_METER_TYPE, default=METER_TWO): selector.SelectSelector(
                selector.SelectSelectorConfig(options=METER_OPTIONS, mode=selector.SelectSelectorMode.DROPDOWN)
            ),
            vol.Optional(CONF_POWER_UNIT, default=DEFAULT_POWER_UNIT): selector.SelectSelector(
                selector.SelectSelectorConfig(options=POWER_UNIT_OPTIONS, mode=selector.SelectSelectorMode.DROPDOWN)
            ),
            vol.Optional(CONF_SAMPLE_INTERVAL, default=DEFAULT_SAMPLE_INTERVAL): int,

            vol.Optional(CONF_DAY_START, default=DEFAULT_DAY_START): selector.TimeSelector(),
            vol.Optional(CONF_NIGHT_START, default=DEFAULT_NIGHT_START): selector.TimeSelector(),
            vol.Optional(CONF_PEAK1_START, default=DEFAULT_PEAK1_START): selector.TimeSelector(),
            vol.Optional(CONF_PEAK1_END, default=DEFAULT_PEAK1_END): selector.TimeSelector(),
            vol.Optional(CONF_PEAK2_START, default=DEFAULT_PEAK2_START): selector.TimeSelector(),
            vol.Optional(CONF_PEAK2_END, default=DEFAULT_PEAK2_END): selector.TimeSelector(),

            # Two-tariff tiers (day/night)
            vol.Optional(CONF_T1_DAY, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T1_NIGHT, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_DAY, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_NIGHT, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_DAY, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_NIGHT, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),

            # Three-tariff tiers (peak/halfpeak/night)
            vol.Optional(CONF_T1_PEAK, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T1_HALFPEAK, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T1_NIGHT_3, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_PEAK, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_HALFPEAK, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_NIGHT_3, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_PEAK, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_HALFPEAK, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_NIGHT_3, default=DEFAULT_TARIFF): _num(DEFAULT_TARIFF),
        })
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return ElectricityOptionsFlow(config_entry)

class ElectricityOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, entry: config_entries.ConfigEntry):
        self.entry = entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        o = self.entry.options
        schema = vol.Schema({
            vol.Optional(CONF_METER_TYPE, default=o.get(CONF_METER_TYPE, METER_TWO)): selector.SelectSelector(
                selector.SelectSelectorConfig(options=METER_OPTIONS, mode=selector.SelectSelectorMode.DROPDOWN)
            ),
            vol.Optional(CONF_POWER_UNIT, default=o.get(CONF_POWER_UNIT, DEFAULT_POWER_UNIT)): selector.SelectSelector(
                selector.SelectSelectorConfig(options=POWER_UNIT_OPTIONS, mode=selector.SelectSelectorMode.DROPDOWN)
            ),
            vol.Optional(CONF_SAMPLE_INTERVAL, default=int(o.get(CONF_SAMPLE_INTERVAL, DEFAULT_SAMPLE_INTERVAL))): int,

            vol.Optional(CONF_DAY_START, default=o.get(CONF_DAY_START, DEFAULT_DAY_START)): selector.TimeSelector(),
            vol.Optional(CONF_NIGHT_START, default=o.get(CONF_NIGHT_START, DEFAULT_NIGHT_START)): selector.TimeSelector(),
            vol.Optional(CONF_PEAK1_START, default=o.get(CONF_PEAK1_START, DEFAULT_PEAK1_START)): selector.TimeSelector(),
            vol.Optional(CONF_PEAK1_END, default=o.get(CONF_PEAK1_END, DEFAULT_PEAK1_END)): selector.TimeSelector(),
            vol.Optional(CONF_PEAK2_START, default=o.get(CONF_PEAK2_START, DEFAULT_PEAK2_START)): selector.TimeSelector(),
            vol.Optional(CONF_PEAK2_END, default=o.get(CONF_PEAK2_END, DEFAULT_PEAK2_END)): selector.TimeSelector(),

            # Two-tariff tiers
            vol.Optional(CONF_T1_DAY, default=float(o.get(CONF_T1_DAY, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T1_NIGHT, default=float(o.get(CONF_T1_NIGHT, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_DAY, default=float(o.get(CONF_T2_DAY, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_NIGHT, default=float(o.get(CONF_T2_NIGHT, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_DAY, default=float(o.get(CONF_T3_DAY, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_NIGHT, default=float(o.get(CONF_T3_NIGHT, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),

            # Three-tariff tiers
            vol.Optional(CONF_T1_PEAK, default=float(o.get(CONF_T1_PEAK, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T1_HALFPEAK, default=float(o.get(CONF_T1_HALFPEAK, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T1_NIGHT_3, default=float(o.get(CONF_T1_NIGHT_3, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_PEAK, default=float(o.get(CONF_T2_PEAK, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_HALFPEAK, default=float(o.get(CONF_T2_HALFPEAK, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T2_NIGHT_3, default=float(o.get(CONF_T2_NIGHT_3, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_PEAK, default=float(o.get(CONF_T3_PEAK, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_HALFPEAK, default=float(o.get(CONF_T3_HALFPEAK, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
            vol.Optional(CONF_T3_NIGHT_3, default=float(o.get(CONF_T3_NIGHT_3, DEFAULT_TARIFF))): _num(DEFAULT_TARIFF),
        })
        return self.async_show_form(step_id="init", data_schema=schema)
