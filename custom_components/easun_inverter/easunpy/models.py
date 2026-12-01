from dataclasses import dataclass, field
from enum import Enum
import datetime
from typing import Dict, Optional, Callable, Any

@dataclass
class BatteryData:
    voltage: float
    current: float
    power: int
    soc: int
    temperature: int
    ac_charging_power: Optional[int] = None

@dataclass
class PVData:
    total_power: int
    charging_power: int
    charging_current: int
    temperature: int
    pv1_voltage: float
    pv1_current: int
    pv1_power: int
    pv2_voltage: float
    pv2_current: int
    pv2_power: int
    pv_generated_today: int
    pv_generated_total: int

@dataclass
class GridData:
    voltage: float
    power: int
    frequency: int
    current: Optional[float] = None

@dataclass
class OutputData:
    voltage: float
    current: float
    power: int
    apparent_power: int
    load_percentage: int
    frequency: int
    l2_voltage: Optional[float] = None
    l2_current: Optional[float] = None
    l2_power: Optional[int] = None
    l2_apparent_power: Optional[int] = None
    l2_load_percentage: Optional[int] = None
    total_current: Optional[float] = None
    total_power: Optional[int] = None
    total_apparent_power: Optional[int] = None
    total_load_percentage: Optional[int] = None

class OperatingMode(Enum):
    POWER_ON = 0
    STANDBY = 1
    SUB = 2
    SBU = 3
    BYPASS = 4
    CHARGING = 5
    FAULT = 6

OUTPUT_SOURCE_PRIORITY_MAP = {
    1: "SUB",
    2: "SBU",
    3: "SUF",
}

CHARGER_SOURCE_PRIORITY_MAP = {
    1: "SOF",
    2: "SNU",
    3: "OSO",
    4: "SOR",
}

@dataclass
class SystemStatus:
    operating_mode: OperatingMode
    mode_name: str 
    inverter_time: datetime.datetime
    output_source_priority: Optional[int] = None
    charger_source_priority: Optional[int] = None
    bulk_charging_voltage: Optional[int] = None
    floating_charging_voltage: Optional[int] = None
    max_charging_current: Optional[int] = None
    max_mains_charging_current: Optional[int] = None
    inverter_temperature: Optional[int] = None
    protocol_number: Optional[int] = None
    serial_number: Optional[str] = None
    output_source_priority_name: Optional[str] = None
    charger_source_priority_name: Optional[str] = None
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RegisterConfig:
    """Configuration for a single register."""
    address: int
    scale_factor: float = 1.0  # Default scale factor is 1.0 (no scaling)
    processor: Optional[Callable[[int], Any]] = None  # Optional custom processor function

@dataclass
class ModelConfig:
    """Complete configuration for an inverter model."""
    name: str
    register_map: Dict[str, RegisterConfig] = field(default_factory=dict)
    write_function_code: int = 0x06
    
    # Helper method to get a register address
    def get_address(self, register_name: str) -> Optional[int]:
        config = self.register_map.get(register_name)
        return config.address if config else None
    
    # Helper method to get a register's scale factor
    def get_scale_factor(self, register_name: str) -> float:
        config = self.register_map.get(register_name)
        return config.scale_factor if config else 1.0
    
    # Helper method to process a register value
    def process_value(self, register_name: str, value: int) -> Any:
        config = self.register_map.get(register_name)
        if not config:
            return value
        
        # Apply custom processor if available
        if config.processor:
            return config.processor(value)
        
        # Otherwise apply scale factor
        return value * config.scale_factor

# Define model configurations
ISOLAR_SMG_II_11K = ModelConfig(
    name="ISOLAR_SMG_II_11K",
    write_function_code=0x10,
    register_map={
        "protocol_number": RegisterConfig(184, processor=int),
        **{f"serial_number_{i}": RegisterConfig(186 + i, processor=lambda v: v & 0xFFFF) for i in range(10)},
        "operation_mode": RegisterConfig(201),
        "ac_charging_power": RegisterConfig(206),
        "inverter_temperature": RegisterConfig(231),
        "battery_voltage": RegisterConfig(277, 0.1),
        "battery_current": RegisterConfig(278, 0.1),
        "battery_power": RegisterConfig(279),
        "battery_soc": RegisterConfig(280),
        "battery_temperature": RegisterConfig(281),
        "pv_total_power": RegisterConfig(302),
        "pv_charging_power": RegisterConfig(303),
        "pv_charging_current": RegisterConfig(304, 0.1),
        "pv_temperature": RegisterConfig(305),
        "pv1_voltage": RegisterConfig(351, 0.1),
        "pv1_current": RegisterConfig(352, 0.1),
        "pv1_power": RegisterConfig(353),
        "pv2_voltage": RegisterConfig(389, 0.1),
        "pv2_current": RegisterConfig(390, 0.1),
        "pv2_power": RegisterConfig(391),
        "grid_voltage": RegisterConfig(338, 0.1),
        "grid_current": RegisterConfig(339, 0.1),
        "grid_power": RegisterConfig(340),
        "grid_frequency": RegisterConfig(203),
        "output_voltage": RegisterConfig(346, 0.1),
        "output_current": RegisterConfig(347, 0.1),
        "output_power": RegisterConfig(348),
        "output_apparent_power": RegisterConfig(349),
        "output_load_percentage": RegisterConfig(350),
        "output_frequency": RegisterConfig(253),
        "output_l2_voltage": RegisterConfig(384, 0.1),
        "output_l2_current": RegisterConfig(385, 0.1),
        "output_l2_power": RegisterConfig(386),
        "output_l2_apparent_power": RegisterConfig(387),
        "output_l2_load_percentage": RegisterConfig(388),
        "output_total_current": RegisterConfig(252, 0.1),
        "output_total_power": RegisterConfig(254),
        "output_total_apparent_power": RegisterConfig(255),
        "output_total_load_percentage": RegisterConfig(256),
        "time_register_0": RegisterConfig(696, processor=int),  # Year
        "time_register_1": RegisterConfig(697, processor=int),  # Month
        "time_register_2": RegisterConfig(698, processor=int),  # Day
        "time_register_3": RegisterConfig(699, processor=int),  # Hour
        "time_register_4": RegisterConfig(700, processor=int),  # Minute
        "time_register_5": RegisterConfig(701, processor=int),  # Second
        "pv_energy_today": RegisterConfig(702, 0.01),
        "pv_energy_total_high": RegisterConfig(703, processor=lambda v: v & 0xFFFF),
        "pv_energy_total_low": RegisterConfig(704, processor=lambda v: v & 0xFFFF),
        "output_mode": RegisterConfig(600, processor=int),
        "output_source_priority": RegisterConfig(601, processor=int),
        "secondary_output_priority": RegisterConfig(602, processor=int),
        "secondary_output_priority_start_time": RegisterConfig(603, processor=int),
        "secondary_output_priority_end_time": RegisterConfig(604, processor=int),
        "output_voltage_setting": RegisterConfig(606, processor=int),
        "output_frequency_setting": RegisterConfig(607, processor=int),
        "op2_overload_alarm": RegisterConfig(608, processor=int),
        "op2_output_allowed": RegisterConfig(609, processor=int),
        "battery_type": RegisterConfig(630, processor=int),
        "battery_overvoltage_protection": RegisterConfig(631, 0.1),
        "charger_source_priority": RegisterConfig(632, processor=int),
        "secondary_charging_priority": RegisterConfig(633, processor=int),
        "secondary_charging_priority_start_time": RegisterConfig(634, processor=int),
        "secondary_charging_priority_end_time": RegisterConfig(635, processor=int),
        "bulk_charging_voltage": RegisterConfig(637, 0.1),
        "floating_charging_voltage": RegisterConfig(638, 0.1),
        "float_waiting_time": RegisterConfig(639, processor=int),
        "max_charging_current": RegisterConfig(640, 0.1),
        "max_mains_charging_current": RegisterConfig(641, 0.1),
        "max_discharge_current_protection": RegisterConfig(642, processor=int),
        "mains_discharge_recovery_voltage": RegisterConfig(643, 0.1),
        "mains_low_voltage_protection": RegisterConfig(644, 0.1),
        "offgrid_op1_low_voltage_protection": RegisterConfig(645, 0.1),
        "offgrid_low_voltage_protection": RegisterConfig(646, 0.1),
        "ac_low_dc_protection_soc": RegisterConfig(647, processor=int),
        "ac_low_dc_recovery_soc": RegisterConfig(648, processor=int),
        "battery_low_cutoff_soc": RegisterConfig(649, processor=int),
        "offgrid_op1_protection_soc": RegisterConfig(650, processor=int),
        "battery_eq_enable": RegisterConfig(651, processor=int),
        "eq_charging_voltage": RegisterConfig(652, 0.1),
        "eq_time": RegisterConfig(653, processor=int),
        "eq_timeout_exit": RegisterConfig(654, processor=int),
        "eq_charging_interval": RegisterConfig(655, processor=int),
        "input_mode": RegisterConfig(677, processor=int),
        "buzzer_mode": RegisterConfig(678, processor=int),
        "lcd_backlight": RegisterConfig(679, processor=int),
        "lcd_auto_return": RegisterConfig(680, processor=int),
        "energy_saving_mode": RegisterConfig(681, processor=int),
        "overload_auto_restart": RegisterConfig(682, processor=int),
        "overtemp_auto_restart": RegisterConfig(683, processor=int),
        "overload_transfer_bypass": RegisterConfig(684, processor=int),
        "dry_contact_mode": RegisterConfig(689, processor=int),
        "auto_mains_output": RegisterConfig(690, processor=int),
        "boot_method": RegisterConfig(693, processor=int),
        "remote_switch": RegisterConfig(694, processor=int),
    }
)

ISOLAR_SMG_II_6K = ModelConfig(
    name="ISOLAR_SMG_II_6K",
    register_map={
        "protocol_number": RegisterConfig(0),  # Not supported
        "operation_mode": RegisterConfig(201),
        "ac_charging_power": RegisterConfig(0),  # Not supported
        "inverter_temperature": RegisterConfig(227),  # Inverter temperature
        "battery_voltage": RegisterConfig(215, 0.1),
        "battery_current": RegisterConfig(216, 0.1),
        "battery_power": RegisterConfig(217),
        "battery_soc": RegisterConfig(229),
        "battery_temperature": RegisterConfig(226),  # Using DCDC temperature
        "pv_total_power": RegisterConfig(223),
        "pv_charging_power": RegisterConfig(224),
        "pv_charging_current": RegisterConfig(234, 0.1),
        "pv_temperature": RegisterConfig(227),  # Using inverter temperature
        "pv1_voltage": RegisterConfig(219, 0.1),
        "pv1_current": RegisterConfig(220, 0.1),
        "pv1_power": RegisterConfig(223),
        "pv2_voltage": RegisterConfig(0),  # Not supported
        "pv2_current": RegisterConfig(0),  # Not supported
        "pv2_power": RegisterConfig(0),    # Not supported
        "grid_voltage": RegisterConfig(202, 0.1),
        "grid_current": RegisterConfig(0),  # Not available
        "grid_power": RegisterConfig(204),
        "grid_frequency": RegisterConfig(203),
        "output_voltage": RegisterConfig(210, 0.1),
        "output_current": RegisterConfig(211, 0.1),
        "output_power": RegisterConfig(213),
        "output_apparent_power": RegisterConfig(214),
        "output_load_percentage": RegisterConfig(225, 0.01),
        "output_frequency": RegisterConfig(212),
        "output_l2_voltage": RegisterConfig(0),  # Not supported
        "output_l2_current": RegisterConfig(0),  # Not supported
        "output_l2_power": RegisterConfig(0),    # Not supported
        "output_l2_apparent_power": RegisterConfig(0),  # Not supported
        "output_l2_load_percentage": RegisterConfig(0),  # Not supported
        "output_total_current": RegisterConfig(0),  # Not supported
        "output_total_power": RegisterConfig(0),    # Not supported
        "output_total_apparent_power": RegisterConfig(0),  # Not supported
        "output_total_load_percentage": RegisterConfig(0),  # Not supported
        "time_register_0": RegisterConfig(696, processor=int),  # Year
        "time_register_1": RegisterConfig(697, processor=int),  # Month
        "time_register_2": RegisterConfig(698, processor=int),  # Day
        "time_register_3": RegisterConfig(699, processor=int),  # Hour
        "time_register_4": RegisterConfig(700, processor=int),  # Minute
        "time_register_5": RegisterConfig(701, processor=int),  # Second
        "pv_energy_today": RegisterConfig(0),  # Not supported
        "pv_energy_total": RegisterConfig(0),  # Not supported
    }
)

# Dictionary of all supported models
MODEL_CONFIGS = {
    "ISOLAR_SMG_II_11K": ISOLAR_SMG_II_11K,
    "ISOLAR_SMG_II_6K": ISOLAR_SMG_II_6K,
}
