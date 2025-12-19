DOMAIN = "electricity_cost"

CONF_PHASE_A = "phase_a"
CONF_PHASE_B = "phase_b"
CONF_PHASE_C = "phase_c"

CONF_METER_TYPE = "meter_type"  # two | three
METER_TWO = "two"
METER_THREE = "three"

# Power unit of phase sensors
CONF_POWER_UNIT = "power_unit"  # kw | w
POWER_UNIT_KW = "kw"
POWER_UNIT_W = "w"
DEFAULT_POWER_UNIT = POWER_UNIT_KW

# Zone times (defaults; editable in Options)
CONF_DAY_START = "day_start"        # two-tariff
CONF_NIGHT_START = "night_start"    # both

# three-tariff peaks (defaults; editable in Options)
CONF_PEAK1_START = "peak1_start"
CONF_PEAK1_END   = "peak1_end"
CONF_PEAK2_START = "peak2_start"
CONF_PEAK2_END   = "peak2_end"

# Fixed tier thresholds (monthly kWh)
TIER1_MAX_KWH = 1200.0
TIER2_MAX_KWH = 6000.0

CONF_SAMPLE_INTERVAL = "sample_interval"
DEFAULT_SAMPLE_INTERVAL = 30

# Manual tariffs (user enters all values)
# two-tariff: day/night
CONF_T1_DAY = "t1_day"
CONF_T1_NIGHT = "t1_night"
CONF_T2_DAY = "t2_day"
CONF_T2_NIGHT = "t2_night"
CONF_T3_DAY = "t3_day"
CONF_T3_NIGHT = "t3_night"

# three-tariff: peak/halfpeak/night
CONF_T1_PEAK = "t1_peak"
CONF_T1_HALFPEAK = "t1_halfpeak"
CONF_T1_NIGHT_3 = "t1_night_3"
CONF_T2_PEAK = "t2_peak"
CONF_T2_HALFPEAK = "t2_halfpeak"
CONF_T2_NIGHT_3 = "t2_night_3"
CONF_T3_PEAK = "t3_peak"
CONF_T3_HALFPEAK = "t3_halfpeak"
CONF_T3_NIGHT_3 = "t3_night_3"

# Defaults (0.0 forces manual entry)
DEFAULT_TARIFF = 0.0

DEFAULT_DAY_START = "07:00"
DEFAULT_NIGHT_START = "23:00"
DEFAULT_PEAK1_START = "08:00"
DEFAULT_PEAK1_END   = "11:00"
DEFAULT_PEAK2_START = "20:00"
DEFAULT_PEAK2_END   = "22:00"

# Entities
ENT_ENERGY_TOTAL = "energy_total"
ENT_ENERGY_MONTH_TOTAL = "energy_month_total"
ENT_ENERGY_TODAY_TOTAL = "energy_today_total"

ENT_ENERGY_TODAY_DAY = "energy_today_day"
ENT_ENERGY_TODAY_NIGHT = "energy_today_night"

ENT_ENERGY_TODAY_PEAK = "energy_today_peak"
ENT_ENERGY_TODAY_HALFPEAK = "energy_today_halfpeak"
ENT_ENERGY_TODAY_NIGHT3 = "energy_today_night3"

ENT_ENERGY_MONTH_DAY = "energy_month_day"
ENT_ENERGY_MONTH_NIGHT = "energy_month_night"

ENT_ENERGY_MONTH_PEAK = "energy_month_peak"
ENT_ENERGY_MONTH_HALFPEAK = "energy_month_halfpeak"
ENT_ENERGY_MONTH_NIGHT3 = "energy_month_night3"

ENT_COST_TODAY = "cost_today"
ENT_COST_MONTH = "cost_month"
ENT_COST_TOTAL = "cost_total"

ENT_DEBUG_DELTA = "debug_delta_kwh"

# Services (tariffs are manual; no presets)
SERVICE_SET_TARIFFS = "set_tariffs"
SERVICE_RELOAD_OPTIONS = "reload_options"
SERVICE_RESET_MONTH = "reset_month"
SERVICE_RESET_TODAY = "reset_today"

STORAGE_VERSION = 1
STORAGE_KEY_FMT = "electricity_cost_{entry_id}"
