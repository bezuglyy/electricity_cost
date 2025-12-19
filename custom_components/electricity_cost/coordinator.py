from __future__ import annotations

import datetime as dt
from typing import Dict, Optional, Tuple

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.helpers.storage import Store
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import *

def _parse_hhmm(s: str) -> dt.time:
    h, m = [int(x) for x in s.split(":")]
    return dt.time(h, m)

def _in_range(t: dt.time, start: dt.time, end: dt.time) -> bool:
    # supports overnight ranges
    if start <= end:
        return start <= t < end
    return t >= start or t < end

class ElectricityCoordinator:
    """Integrate 3-phase power (kW) into kWh and compute tiered monthly cost.
    Tiers: 0-1200, 1200-6000, >6000 kWh per month (fixed).
    Meter type:
      - two: day/night
      - three: peak/halfpeak/night
    Tariffs are MANUAL (user enters all values). No presets.
    """

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry):
        self.hass = hass
        self.entry = entry
        self.data = entry.data
        self.options = entry.options

        self._phase_entities = (
            self.data[CONF_PHASE_A],
            self.data[CONF_PHASE_B],
            self.data[CONF_PHASE_C],
        )

        self._store = Store(self.hass, STORAGE_VERSION, STORAGE_KEY_FMT.format(entry_id=self.entry.entry_id))

        self._unsubs = []
        self._sample_interval = int(self.options.get(CONF_SAMPLE_INTERVAL, DEFAULT_SAMPLE_INTERVAL))

        # runtime
        self._last_ts: Optional[dt.datetime] = None
        self._last_power_kw: float = 0.0
        self._last_delta_kwh: float = 0.0

        # accumulators
        self.energy_total_kwh = 0.0
        self.cost_total = 0.0

        self.today_energy: Dict[str, float] = {}
        self.month_energy: Dict[str, float] = {}

        self.cost_today = 0.0
        self.cost_month = 0.0

        self.month_total_kwh = 0.0  # for tiering

        self._cached_day: Optional[int] = None
        self._cached_month: Optional[int] = None

        self._load_options()

    def _load_options(self):
        o = self.options
        self.meter_type = o.get(CONF_METER_TYPE, METER_TWO)
        self.power_unit = o.get(CONF_POWER_UNIT, DEFAULT_POWER_UNIT)
        self.day_start = _parse_hhmm(o.get(CONF_DAY_START, DEFAULT_DAY_START))
        self.night_start = _parse_hhmm(o.get(CONF_NIGHT_START, DEFAULT_NIGHT_START))

        self.peak1_start = _parse_hhmm(o.get(CONF_PEAK1_START, DEFAULT_PEAK1_START))
        self.peak1_end   = _parse_hhmm(o.get(CONF_PEAK1_END, DEFAULT_PEAK1_END))
        self.peak2_start = _parse_hhmm(o.get(CONF_PEAK2_START, DEFAULT_PEAK2_START))
        self.peak2_end   = _parse_hhmm(o.get(CONF_PEAK2_END, DEFAULT_PEAK2_END))

        # tariffs: tier -> zone -> rate
        self.tariffs_two = {
            1: {"day": float(o.get(CONF_T1_DAY, DEFAULT_TARIFF)), "night": float(o.get(CONF_T1_NIGHT, DEFAULT_TARIFF))},
            2: {"day": float(o.get(CONF_T2_DAY, DEFAULT_TARIFF)), "night": float(o.get(CONF_T2_NIGHT, DEFAULT_TARIFF))},
            3: {"day": float(o.get(CONF_T3_DAY, DEFAULT_TARIFF)), "night": float(o.get(CONF_T3_NIGHT, DEFAULT_TARIFF))},
        }
        self.tariffs_three = {
            1: {"peak": float(o.get(CONF_T1_PEAK, DEFAULT_TARIFF)), "halfpeak": float(o.get(CONF_T1_HALFPEAK, DEFAULT_TARIFF)), "night": float(o.get(CONF_T1_NIGHT_3, DEFAULT_TARIFF))},
            2: {"peak": float(o.get(CONF_T2_PEAK, DEFAULT_TARIFF)), "halfpeak": float(o.get(CONF_T2_HALFPEAK, DEFAULT_TARIFF)), "night": float(o.get(CONF_T2_NIGHT_3, DEFAULT_TARIFF))},
            3: {"peak": float(o.get(CONF_T3_PEAK, DEFAULT_TARIFF)), "halfpeak": float(o.get(CONF_T3_HALFPEAK, DEFAULT_TARIFF)), "night": float(o.get(CONF_T3_NIGHT_3, DEFAULT_TARIFF))},
        }

        # init zone dicts
        if self.meter_type == METER_THREE:
            self.today_energy.setdefault("peak", 0.0)
            self.today_energy.setdefault("halfpeak", 0.0)
            self.today_energy.setdefault("night", 0.0)
            self.month_energy.setdefault("peak", 0.0)
            self.month_energy.setdefault("halfpeak", 0.0)
            self.month_energy.setdefault("night", 0.0)
        else:
            self.today_energy.setdefault("day", 0.0)
            self.today_energy.setdefault("night", 0.0)
            self.month_energy.setdefault("day", 0.0)
            self.month_energy.setdefault("night", 0.0)

    async def async_initialize(self):
        await self._load_store()
        self._subscribe()
        now = dt_util.now()
        self._cached_day = now.day
        self._cached_month = now.month
        self._last_ts = now
        self._last_power_kw = self._read_total_power_kw()

    def _subscribe(self):
        self._unsubs.append(async_track_state_change_event(self.hass, list(self._phase_entities), self._handle_power_change))
        self._unsubs.append(async_track_time_interval(self.hass, self._handle_timer, dt.timedelta(seconds=max(5, self._sample_interval))))

    def _read_total_power_kw(self) -> float:
        total = 0.0
        for ent_id in self._phase_entities:
            st = self.hass.states.get(ent_id)
            if not st or st.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            try:
                total += float(st.state)
            except Exception:
                continue
        if self.power_unit == POWER_UNIT_W:
            total = total / 1000.0
        return max(0.0, total)

    async def _handle_power_change(self, event):
        self._last_power_kw = self._read_total_power_kw()

    def _zone(self, ts: dt.datetime) -> str:
        t = ts.time()
        # night range: night_start -> day_start (overnight)
        if _in_range(t, self.night_start, self.day_start):
            return "night"

        if self.meter_type == METER_TWO:
            return "day"

        # three tariff: peak windows, else halfpeak (excluding night already)
        if _in_range(t, self.peak1_start, self.peak1_end) or _in_range(t, self.peak2_start, self.peak2_end):
            return "peak"
        return "halfpeak"

    def _tier_slices(self, prev_total: float, delta_kwh: float):
        # yields (tier, kwh_in_tier) for this delta
        remaining = delta_kwh
        cur = prev_total
        while remaining > 1e-12:
            if cur < TIER1_MAX_KWH:
                tier = 1
                cap = TIER1_MAX_KWH - cur
            elif cur < TIER2_MAX_KWH:
                tier = 2
                cap = TIER2_MAX_KWH - cur
            else:
                tier = 3
                cap = remaining
            take = min(remaining, cap)
            yield tier, take
            cur += take
            remaining -= take

    def _rate(self, tier: int, zone: str) -> float:
        if self.meter_type == METER_THREE:
            return float(self.tariffs_three[tier][zone])
        return float(self.tariffs_two[tier][zone])

    def _add_cost_tiered(self, delta_kwh: float, zone: str):
        prev = self.month_total_kwh
        for tier, take in self._tier_slices(prev, delta_kwh):
            rate = self._rate(tier, zone)
            self.cost_month += take * rate
            self.cost_today += take * rate
            self.cost_total += take * rate
            prev += take
        self.month_total_kwh += delta_kwh

    async def _handle_timer(self, now: dt.datetime):
        await self._handle_resets(now)

        if self._last_ts is None:
            self._last_ts = now
            self._last_power_kw = self._read_total_power_kw()
            return

        dt_hours = (now - self._last_ts).total_seconds() / 3600.0
        if dt_hours <= 0:
            self._last_ts = now
            return

        p = self._last_power_kw
        delta_kwh = max(0.0, p * dt_hours)
        self._last_delta_kwh = delta_kwh

        if delta_kwh > 0:
            zone = self._zone(now)

            self.energy_total_kwh += delta_kwh
            self.today_energy[zone] = self.today_energy.get(zone, 0.0) + delta_kwh
            self.month_energy[zone] = self.month_energy.get(zone, 0.0) + delta_kwh

            self._add_cost_tiered(delta_kwh, zone)

        self._last_ts = now
        self._last_power_kw = self._read_total_power_kw()

        # save every ~5 minutes
        if now.minute % 5 == 0 and now.second < 5:
            await self._save_store()

    async def _handle_resets(self, ts: dt.datetime):
        if self._cached_day != ts.day:
            self._cached_day = ts.day
            await self.async_reset_today(save=False)
            await self._save_store()

        if self._cached_month != ts.month:
            self._cached_month = ts.month
            await self.async_reset_month(save=False)
            await self._save_store()

    async def async_reset_today(self, save: bool = True):
        self.cost_today = 0.0
        # reset only zones relevant to meter type
        if self.meter_type == METER_THREE:
            self.today_energy = {"peak": 0.0, "halfpeak": 0.0, "night": 0.0}
        else:
            self.today_energy = {"day": 0.0, "night": 0.0}
        if save:
            await self._save_store()

    async def async_reset_month(self, save: bool = True):
        self.cost_month = 0.0
        self.month_total_kwh = 0.0
        if self.meter_type == METER_THREE:
            self.month_energy = {"peak": 0.0, "halfpeak": 0.0, "night": 0.0}
        else:
            self.month_energy = {"day": 0.0, "night": 0.0}
        if save:
            await self._save_store()

    async def async_set_tariffs(self, data: Dict):
        # Manual update via service: expects keys matching options names
        new = dict(self.entry.options)
        for k, v in data.items():
            if k in new:
                try:
                    new[k] = float(v)
                except Exception:
                    new[k] = v
        self.hass.config_entries.async_update_entry(self.entry, options=new)

    async def async_options_updated(self):
        self.options = self.entry.options
        old_interval = self._sample_interval
        self._sample_interval = int(self.options.get(CONF_SAMPLE_INTERVAL, DEFAULT_SAMPLE_INTERVAL))
        self._load_options()

        if self._sample_interval != old_interval:
            # resubscribe timer
            for u in self._unsubs:
                try:
                    u()
                except Exception:
                    pass
            self._unsubs.clear()
            self._subscribe()

    async def _load_store(self):
        data = await self._store.async_load() or {}

        self.energy_total_kwh = float(data.get("energy_total_kwh", 0.0))
        self.cost_total = float(data.get("cost_total", 0.0))

        self.today_energy = data.get("today_energy", {})
        self.month_energy = data.get("month_energy", {})

        self.cost_today = float(data.get("cost_today", 0.0))
        self.cost_month = float(data.get("cost_month", 0.0))
        self.month_total_kwh = float(data.get("month_total_kwh", 0.0))

        # if meter type changed between runs, normalize dicts
        self._load_options()

    async def _save_store(self):
        await self._store.async_save({
            "energy_total_kwh": self.energy_total_kwh,
            "cost_total": self.cost_total,
            "today_energy": self.today_energy,
            "month_energy": self.month_energy,
            "cost_today": self.cost_today,
            "cost_month": self.cost_month,
            "month_total_kwh": self.month_total_kwh,
        })
