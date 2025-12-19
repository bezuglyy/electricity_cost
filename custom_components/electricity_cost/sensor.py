from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfEnergy
from homeassistant.helpers.entity import DeviceInfo

from .const import *
from .coordinator import ElectricityCoordinator

RUB = "RUB"

async def async_setup_entry(hass, entry, async_add_entities):
    coord: ElectricityCoordinator = hass.data[DOMAIN][entry.entry_id]

    dev = DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title or "Стоимость электричества",
        manufacturer="Custom",
        model="Tiered cost (manual tariffs)",
    )

    ents = [
        EnergyTotal(coord, entry.entry_id, dev),
        EnergyTodayTotal(coord, entry.entry_id, dev),
        EnergyMonthTotal(coord, entry.entry_id, dev),
        CostToday(coord, entry.entry_id, dev),
        CostMonth(coord, entry.entry_id, dev),
        CostTotal(coord, entry.entry_id, dev),
        DebugDelta(coord, entry.entry_id, dev),
    ]

    if coord.meter_type == METER_TWO:
        ents += [
            EnergyTodayDay(coord, entry.entry_id, dev),
            EnergyTodayNight(coord, entry.entry_id, dev),
            EnergyMonthDay(coord, entry.entry_id, dev),
            EnergyMonthNight(coord, entry.entry_id, dev),
        ]
    else:
        ents += [
            EnergyTodayPeak(coord, entry.entry_id, dev),
            EnergyTodayHalfPeak(coord, entry.entry_id, dev),
            EnergyTodayNight3(coord, entry.entry_id, dev),
            EnergyMonthPeak(coord, entry.entry_id, dev),
            EnergyMonthHalfPeak(coord, entry.entry_id, dev),
            EnergyMonthNight3(coord, entry.entry_id, dev),
        ]

    async_add_entities(ents)

class _Base(SensorEntity):
    _attr_has_entity_name = True
    def __init__(self, coord: ElectricityCoordinator, entry_id: str, device: DeviceInfo, unique_suffix: str, name: str):
        self.coordinator = coord
        self._attr_device_info = device
        self._attr_unique_id = f"{entry_id}_{unique_suffix}"
        self._attr_name = name
    @property
    def available(self): return True

class _Energy(_Base):
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

class _Money(_Base):
    _attr_native_unit_of_measurement = RUB
    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING

class EnergyTotal(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_TOTAL, "Энергия всего")
    @property
    def native_value(self): return round(self.coordinator.energy_total_kwh, 5)

class EnergyTodayTotal(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_TODAY_TOTAL, "Энергия сегодня (итого)")
    @property
    def native_value(self): return round(sum(self.coordinator.today_energy.values()), 5)

class EnergyMonthTotal(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_MONTH_TOTAL, "Энергия месяц (итого)")
    @property
    def native_value(self): return round(sum(self.coordinator.month_energy.values()), 5)

class CostToday(_Money):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_COST_TODAY, "Стоимость сегодня")
    @property
    def native_value(self): return round(self.coordinator.cost_today, 2)

class CostMonth(_Money):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_COST_MONTH, "Стоимость месяц")
    @property
    def native_value(self): return round(self.coordinator.cost_month, 2)

class CostTotal(_Money):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_COST_TOTAL, "Стоимость всего")
    @property
    def native_value(self): return round(self.coordinator.cost_total, 2)

class DebugDelta(_Base):
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_icon = "mdi:timeline-clock-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_DEBUG_DELTA, "Отладка: ΔкВт·ч")
    @property
    def native_value(self): return round(self.coordinator._last_delta_kwh, 6)

# --- two tariff ---
class EnergyTodayDay(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_TODAY_DAY, "Энергия сегодня (день)")
    @property
    def native_value(self): return round(self.coordinator.today_energy.get("day", 0.0), 5)

class EnergyTodayNight(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_TODAY_NIGHT, "Энергия сегодня (ночь)")
    @property
    def native_value(self): return round(self.coordinator.today_energy.get("night", 0.0), 5)

class EnergyMonthDay(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_MONTH_DAY, "Энергия месяц (день)")
    @property
    def native_value(self): return round(self.coordinator.month_energy.get("day", 0.0), 5)

class EnergyMonthNight(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_MONTH_NIGHT, "Энергия месяц (ночь)")
    @property
    def native_value(self): return round(self.coordinator.month_energy.get("night", 0.0), 5)

# --- three tariff ---
class EnergyTodayPeak(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_TODAY_PEAK, "Энергия сегодня (пик)")
    @property
    def native_value(self): return round(self.coordinator.today_energy.get("peak", 0.0), 5)

class EnergyTodayHalfPeak(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_TODAY_HALFPEAK, "Энергия сегодня (полупик)")
    @property
    def native_value(self): return round(self.coordinator.today_energy.get("halfpeak", 0.0), 5)

class EnergyTodayNight3(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_TODAY_NIGHT3, "Энергия сегодня (ночь)")
    @property
    def native_value(self): return round(self.coordinator.today_energy.get("night", 0.0), 5)

class EnergyMonthPeak(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_MONTH_PEAK, "Энергия месяц (пик)")
    @property
    def native_value(self): return round(self.coordinator.month_energy.get("peak", 0.0), 5)

class EnergyMonthHalfPeak(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_MONTH_HALFPEAK, "Энергия месяц (полупик)")
    @property
    def native_value(self): return round(self.coordinator.month_energy.get("halfpeak", 0.0), 5)

class EnergyMonthNight3(_Energy):
    def __init__(self,c,e,d): super().__init__(c,e,d, ENT_ENERGY_MONTH_NIGHT3, "Энергия месяц (ночь)")
    @property
    def native_value(self): return round(self.coordinator.month_energy.get("night", 0.0), 5)
