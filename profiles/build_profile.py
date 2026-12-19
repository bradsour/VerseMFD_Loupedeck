"""Generate standalone, importable VerseMFD profiles for all Loupedeck CT-family devices,
plus `auto-pages.json` for offset-aware, live game-state Auto Follow in `main.js`.

Supported devices (all validated against `profiles/catalog.json`):
- Loupedeck CT               (`Loupedeck20`, 4x3 = 12 touch keys, 6 dials, 8 round, 12 square)
- Loupedeck Live             (`Loupedeck30`, 4x3 = 12 touch keys, 6 dials, 8 round)
- Razer Stream Controller    (`Loupedeck40`, 4x3 = 12 touch keys, 6 dials, 8 round)
- Loupedeck Live S           (`Loupedeck50`, 5x3 = 15 touch keys, 2 dials, 4 round)
- Razer Stream Controller X  (`Loupedeck60`, 5x3 = 15 LCD keys, 0 dials, 0 round)
"""
import datetime
import json
from pathlib import Path
import uuid
import zipfile

ROOT = Path(__file__).resolve().parent
MODULE_ROOT = ROOT.parent
DIST_DIR = MODULE_ROOT / 'dist'
CATALOG = json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8-sig'))
ACTIONS = {a[0]: a for a in CATALOG['actions']}
VALUES = {v[0]: v for v in CATALOG['values']}
NAMESPACE = uuid.UUID('0153e447-514a-40c8-a2d5-926c5163f944')
PLUGIN = 'VerseMFDLoupedeck'
PROFILE_VERSION = '1.0.0'


def ident(name):
    return uuid.uuid5(NAMESPACE, name).hex.upper()


def action(label, name, show='_auto', style='_auto'):
    return dict(label=label, press='g:' + name, show=show, style=style)


def local_action(label, name, show='none', style='_auto'):
    return dict(label=label, press='l:' + name, show=show, style=style)


def value(label, path, style='_auto'):
    return dict(label=label, press='_none', show=path, style=style)


F = 'vehicle.state.flight.instruments.'
S = 'vehicle.state.flight.settings.'
P = 'vehicle.state.power.'
V = 'actor.vitals.'
Q = 'vehicle.state.quantum_travel.'
W = 'vehicle.state.annunciators.'
C = 'actor.state.tracked_contract.details.'
D = 'game.debug.'

# Ordered circular catalog of all 16 Star Citizen role & game-state pages.
# Each entry provides:
#   - 15 slots (5x3) for Live S and Razer Stream Controller X
#   - 12 curated slots (4x3) for Loupedeck CT, Loupedeck Live, and Razer Stream Controller
LOGICAL_PAGES = [
    ('flight', 'Flight', [
        value('Speed', F+'speed'), value('Heading', F+'heading'), value('Altitude', F+'altitude'), value('Vertical speed', F+'vertical_speed_indicator'), value('Hydrogen', F+'hydrogen_fuel','bar'),
        action('Flight ready','v_flightready'), action('Landing gear','v_toggle_landing_system'), action('Master mode','v_master_mode_cycle'), action('VTOL','v_vtol_toggle'), action('Coupled','v_ifcs_vector_decoupling_toggle'),
        action('Speed limiter','v_ifcs_speed_limiter_toggle'), action('G-safe','v_ifcs_toggle_gforce_safety'), value('Boost reserve', F+'boost.reserves','bar'), action('Proximity','v_ifcs_proximity_assist_toggle'), value('Operator mode','actor.state.operator_mode'),
    ], [
        value('Speed', F+'speed'), value('Heading', F+'heading'), value('Altitude', F+'altitude'), value('Hydrogen', F+'hydrogen_fuel','bar'),
        action('Flight ready','v_flightready'), action('Landing gear','v_toggle_landing_system'), action('Master mode','v_master_mode_cycle'), action('VTOL','v_vtol_toggle'),
        action('Coupled','v_ifcs_vector_decoupling_toggle'), action('Speed limiter','v_ifcs_speed_limiter_toggle'), action('G-safe','v_ifcs_toggle_gforce_safety'), value('Boost reserve', F+'boost.reserves','bar'),
    ]),
    ('preflight', 'Pre-flight', [
        action('Flight ready','v_flightready'), action('Ship power','v_power_toggle'), action('Engines','v_power_toggle_thrusters'), action('Shields power','v_power_toggle_shields'), action('Weapons power','v_power_toggle_weapons'),
        action('Landing gear','v_toggle_landing_system'), action('VTOL','v_vtol_toggle'), action('Doors','v_toggle_all_doors'), action('Door locks','v_toggle_all_doorlocks'), action('Ship lights','v_lights','vehicle.state.lights_enabled'),
        action('ATC request','v_atc_request'), action('Loading area','v_atc_loading_area_request'), action('Starmap','v_starmap'), value('Hydrogen', F+'hydrogen_fuel','bar'), value('Quantum fuel', F+'quantum_fuel','bar'),
    ], [
        action('Flight ready','v_flightready'), action('Ship power','v_power_toggle'), action('Engines','v_power_toggle_thrusters'), action('Shields power','v_power_toggle_shields'),
        action('Landing gear','v_toggle_landing_system'), action('VTOL','v_vtol_toggle'), action('Doors','v_toggle_all_doors'), action('Door locks','v_toggle_all_doorlocks'),
        action('Ship lights','v_lights','vehicle.state.lights_enabled'), action('ATC request','v_atc_request'), action('Starmap','v_starmap'), value('Hydrogen', F+'hydrogen_fuel','bar'),
    ]),
    ('flight_assists', 'Flight assists', [
        action('IFCS','v_ifcs_core_toggle'), action('Stability','v_ifcs_stability_toggle'), action('ESP','v_ifcs_toggle_esp'), action('Comstab','v_ifcs_command_toggle'), action('Gravity comp','v_ifcs_gravity_compensation_toggle'),
        action('Wind comp','v_ifcs_wind_compensation_toggle'), action('Speed limiter','v_ifcs_speed_limiter_toggle'), action('Speed limit +','v_ifcs_speed_limiter_up'), action('Speed limit -','v_ifcs_speed_limiter_down'), action('Throttle mode','v_ifcs_throttle_swap_mode'),
        action('G-safe','v_ifcs_toggle_gforce_safety'), action('Coupled','v_ifcs_vector_decoupling_toggle'), action('Advanced HUD','v_flight_advanced_hud_toggle'), action('Light amp','v_light_amplification_toggle'), action('Reset peak G','v_ifcs_reset_gmeter_max',F+'g_meter.max'),
    ], [
        action('IFCS','v_ifcs_core_toggle'), action('Stability','v_ifcs_stability_toggle'), action('ESP','v_ifcs_toggle_esp'), action('Comstab','v_ifcs_command_toggle'),
        action('Gravity comp','v_ifcs_gravity_compensation_toggle'), action('Wind comp','v_ifcs_wind_compensation_toggle'), action('Speed limiter','v_ifcs_speed_limiter_toggle'), action('Throttle mode','v_ifcs_throttle_swap_mode'),
        action('G-safe','v_ifcs_toggle_gforce_safety'), action('Coupled','v_ifcs_vector_decoupling_toggle'), action('Advanced HUD','v_flight_advanced_hud_toggle'), action('Light amp','v_light_amplification_toggle'),
    ]),
    ('quantum', 'Navigation', [
        action('Quantum mode','v_set_quantum_mode'), action('Quantum drive','v_toggle_qdrive_engagement'), value('Quantum spool',Q+'spool_ratio','bar'), value('Calibration',Q+'calibration_ratio','bar'), value('Quantum fuel',F+'quantum_fuel','bar'),
        value('Destination',Q+'destination.display_name'), value('Quantum ETA',Q+'eta_seconds'), value('Distance left',Q+'remaining_distance_m'), action('NAV mode','v_master_mode_set_nav','vehicle.state.master_mode.mode'), action('SCM mode','v_master_mode_set_scm','vehicle.state.master_mode.mode'),
        action('Starmap','v_starmap'), action('ATC request','v_atc_request'), action('Dock request','v_toggle_docking_request'), action('Target hail','v_target_hail'), action('Radar ping','v_invoke_ping'),
    ], [
        action('Quantum mode','v_set_quantum_mode'), action('Quantum drive','v_toggle_qdrive_engagement'), value('Quantum spool',Q+'spool_ratio','bar'), value('Quantum fuel',F+'quantum_fuel','bar'),
        value('Destination',Q+'destination.display_name'), value('Quantum ETA',Q+'eta_seconds'), action('NAV mode','v_master_mode_set_nav','vehicle.state.master_mode.mode'), action('SCM mode','v_master_mode_set_scm','vehicle.state.master_mode.mode'),
        action('Starmap','v_starmap'), action('ATC request','v_atc_request'), action('Dock request','v_toggle_docking_request'), action('Radar ping','v_invoke_ping'),
    ]),
    ('combat', 'Combat', [
        value('Hull','vehicle.state.health','bar'), value('Shields','vehicle.state.shields.level','bar'), action('Guns mode','v_set_guns_mode'), action('Gimbals','v_weapon_gimbals_state_toggle'), action('Stagger fire','v_weapon_staggered_fire_toggle'),
        action('PIP precision','v_weapon_pip_prec_line_toggle'), action('PIP grouping','v_weapon_pip_combination_type_toggle'), action('Lead / lag','v_weapon_pip_toggle_lead_lag'), action('PIP fade','v_weapon_pip_fade_toggle'), action('Weapon UI','v_weapon_ui_scale_toggle'),
        action('Weapons power','v_power_toggle_weapons'), action('Shields power','v_power_toggle_shields'), action('Remote turret 1','v_enter_remote_turret_1'), action('Remote turret 2','v_enter_remote_turret_2'), action('Remote turret 3','v_enter_remote_turret_3'),
    ], [
        value('Hull','vehicle.state.health','bar'), value('Shields','vehicle.state.shields.level','bar'), action('Guns mode','v_set_guns_mode'), action('Gimbals','v_weapon_gimbals_state_toggle'),
        action('Stagger fire','v_weapon_staggered_fire_toggle'), action('PIP precision','v_weapon_pip_prec_line_toggle'), action('Lead / lag','v_weapon_pip_toggle_lead_lag'), action('Weapon UI','v_weapon_ui_scale_toggle'),
        action('Weapons power','v_power_toggle_weapons'), action('Shields power','v_power_toggle_shields'), action('Remote turret 1','v_enter_remote_turret_1'), action('Remote turret 2','v_enter_remote_turret_2'),
    ]),
    ('turret', 'Turret', [
        value('Hull','vehicle.state.health','bar'), value('Shields','vehicle.state.shields.level','bar'), action('Weapons power','v_power_toggle_weapons'), action('Shields power','v_power_toggle_shields'), value('Turret NVG','turret.light_amplification'),
        action('Gimbals','v_weapon_gimbals_state_toggle'), action('Stagger fire','v_weapon_staggered_fire_toggle'), action('PIP precision','v_weapon_pip_prec_line_toggle'), action('PIP grouping','v_weapon_pip_combination_type_toggle'), action('Lead / lag','v_weapon_pip_toggle_lead_lag'),
        action('PIP fade','v_weapon_pip_fade_toggle'), action('Weapon UI','v_weapon_ui_scale_toggle'), action('Light amp','v_light_amplification_toggle'), action('Radar ping','v_invoke_ping'), action('Target hail','v_target_hail'),
    ], [
        value('Hull','vehicle.state.health','bar'), value('Shields','vehicle.state.shields.level','bar'), action('Weapons power','v_power_toggle_weapons'), action('Shields power','v_power_toggle_shields'),
        action('Gimbals','v_weapon_gimbals_state_toggle'), action('Stagger fire','v_weapon_staggered_fire_toggle'), action('PIP precision','v_weapon_pip_prec_line_toggle'), action('Lead / lag','v_weapon_pip_toggle_lead_lag'),
        action('Weapon UI','v_weapon_ui_scale_toggle'), action('Light amp','v_light_amplification_toggle'), action('Radar ping','v_invoke_ping'), action('Target hail','v_target_hail'),
    ]),
    ('crew', 'Ship systems', [
        action('Ship power','v_power_toggle'), action('Engines','v_power_toggle_thrusters'), action('Shields power','v_power_toggle_shields'), action('Weapons power','v_power_toggle_weapons'), value('Coolers',P+'coolers'),
        value('Sensors',P+'sensors'), value('Life support',P+'life_support'), value('Gravity gen',P+'gravity_generators'), value('Shield emitters',P+'shield_emitters'), action('Ship lights','v_lights','vehicle.state.lights_enabled'),
        action('Doors','v_toggle_all_doors'), action('Door locks','v_toggle_all_doorlocks'), action('Port locks','v_toggle_all_portlocks'), action('Transformation','v_transform_cycle'), value('Ship model','vehicle.state.class_name'),
    ], [
        action('Ship power','v_power_toggle'), action('Engines','v_power_toggle_thrusters'), action('Shields power','v_power_toggle_shields'), action('Weapons power','v_power_toggle_weapons'),
        value('Coolers',P+'coolers'), value('Sensors',P+'sensors'), value('Life support',P+'life_support'), action('Ship lights','v_lights','vehicle.state.lights_enabled'),
        action('Doors','v_toggle_all_doors'), action('Door locks','v_toggle_all_doorlocks'), action('Port locks','v_toggle_all_portlocks'), action('Transformation','v_transform_cycle'),
    ]),
    ('scanning', 'Scanning', [
        action('Scan mode','v_set_scan_mode'), action('Trigger scan','v_scanning_trigger_scan'), action('Scan focus +','v_inc_scan_focus_level'), action('Scan focus -','v_dec_scan_focus_level'), action('Radar ping','v_invoke_ping'),
        value('Speed', F+'speed'), value('Heading', F+'heading'), value('Altitude', F+'altitude'), value('Hull','vehicle.state.health','bar'), value('Shields','vehicle.state.shields.level','bar'),
        action('Target hail','v_target_hail'), action('Starmap','v_starmap'), action('Flight mode','v_set_flight_mode'), action('Guns mode','v_set_guns_mode'), action('Mining mode','v_set_mining_mode'),
    ], [
        action('Scan mode','v_set_scan_mode'), action('Trigger scan','v_scanning_trigger_scan'), action('Scan focus +','v_inc_scan_focus_level'), action('Scan focus -','v_dec_scan_focus_level'),
        action('Radar ping','v_invoke_ping'), value('Speed', F+'speed'), value('Heading', F+'heading'), value('Hull','vehicle.state.health','bar'),
        action('Target hail','v_target_hail'), action('Starmap','v_starmap'), action('Flight mode','v_set_flight_mode'), action('Guns mode','v_set_guns_mode'),
    ]),
    ('mining', 'Mining', [
        action('Mining mode','v_set_mining_mode'), action('Laser type','v_toggle_mining_laser_type'), action('Permanent mod','v_mining_use_permanent_modifier'), action('Consumable 1','v_mining_use_consumable1'), action('Consumable 2','v_mining_use_consumable2'),
        action('Consumable 3','v_mining_use_consumable3'), action('Scan mode','v_set_scan_mode'), action('Scan focus +','v_inc_scan_focus_level'), action('Scan focus -','v_dec_scan_focus_level'), action('Trigger scan','v_scanning_trigger_scan'),
        action('Radar ping','v_invoke_ping'), value('Can mine','vmfd.can.mining'), value('Hydrogen',F+'hydrogen_fuel','bar'), value('Hull','vehicle.state.health','bar'), action('Flight mode','v_set_flight_mode'),
    ], [
        action('Mining mode','v_set_mining_mode'), action('Laser type','v_toggle_mining_laser_type'), action('Permanent mod','v_mining_use_permanent_modifier'), action('Consumable 1','v_mining_use_consumable1'),
        action('Consumable 2','v_mining_use_consumable2'), action('Consumable 3','v_mining_use_consumable3'), action('Scan mode','v_set_scan_mode'), action('Trigger scan','v_scanning_trigger_scan'),
        action('Radar ping','v_invoke_ping'), value('Hydrogen',F+'hydrogen_fuel','bar'), value('Hull','vehicle.state.health','bar'), action('Flight mode','v_set_flight_mode'),
    ]),
    ('salvage', 'Salvage', [
        action('Salvage mode','v_set_salvage_mode'), action('All heads','v_salvage_focus_all_heads'), action('Left head','v_salvage_focus_left'), action('Right head','v_salvage_focus_right'), action('Fracture','v_salvage_focus_fracture'),
        action('Disintegrate','v_salvage_focus_disintegrate'), action('Focus modifier','v_salvage_cycle_modifiers_focused'), action('Left modifier','v_salvage_cycle_modifiers_left'), action('Right modifier','v_salvage_cycle_modifiers_right'), action('Structure mod','v_salvage_cycle_modifiers_structural'),
        action('Spacing +','v_salvage_increase_beam_spacing'), action('Spacing -','v_salvage_decrease_beam_spacing'), action('Beam axis','v_salvage_toggle_beam_spacing_axis'), action('Gimbal mode','v_salvage_toggle_gimbal_mode'), action('Reset gimbal','v_salvage_reset_gimbal'),
    ], [
        action('Salvage mode','v_set_salvage_mode'), action('All heads','v_salvage_focus_all_heads'), action('Left head','v_salvage_focus_left'), action('Right head','v_salvage_focus_right'),
        action('Fracture','v_salvage_focus_fracture'), action('Disintegrate','v_salvage_focus_disintegrate'), action('Focus modifier','v_salvage_cycle_modifiers_focused'), action('Structure mod','v_salvage_cycle_modifiers_structural'),
        action('Spacing +','v_salvage_increase_beam_spacing'), action('Spacing -','v_salvage_decrease_beam_spacing'), action('Beam axis','v_salvage_toggle_beam_spacing_axis'), action('Gimbal mode','v_salvage_toggle_gimbal_mode'),
    ]),
    ('refuel', 'Cargo and support', [
        action('Loading area','v_atc_loading_area_request'), action('Tractor extend','tractor_beam_vehicle_increase_distance'), action('Tractor retract','tractor_beam_vehicle_decrease_distance'), action('Refuel mode','v_set_refuel_mode'), value('Can tractor','vmfd.can.tractor'),
        action('Open doors','v_open_all_doors'), action('Close doors','v_close_all_doors'), action('Lock doors','v_lock_all_doors'), action('Unlock doors','v_unlock_all_doors'), action('Lock ports','v_lock_all_ports'),
        action('Unlock ports','v_unlock_all_ports'), action('Lights on','v_lights_on','vehicle.state.lights_enabled'), action('Lights off','v_lights_off','vehicle.state.lights_enabled'), value('Can refuel','vmfd.can.refuel'), action('Target hail','v_target_hail'),
    ], [
        action('Loading area','v_atc_loading_area_request'), action('Tractor extend','tractor_beam_vehicle_increase_distance'), action('Tractor retract','tractor_beam_vehicle_decrease_distance'), action('Refuel mode','v_set_refuel_mode'),
        action('Open doors','v_open_all_doors'), action('Close doors','v_close_all_doors'), action('Lock doors','v_lock_all_doors'), action('Unlock doors','v_unlock_all_doors'),
        action('Lock ports','v_lock_all_ports'), action('Unlock ports','v_unlock_all_ports'), action('Ship lights','v_lights','vehicle.state.lights_enabled'), action('Target hail','v_target_hail'),
    ]),
    ('ground_vehicle', 'Ground vehicle', [
        value('Speed', F+'speed'), value('Heading', F+'heading'), value('Hull','vehicle.state.health','bar'), value('Shields','vehicle.state.shields.level','bar'), value('Hydrogen', F+'hydrogen_fuel','bar'),
        action('Flight ready','v_flightready'), action('Ship power','v_power_toggle'), action('Engines','v_power_toggle_thrusters'), action('Ship lights','v_lights','vehicle.state.lights_enabled'), action('Doors','v_toggle_all_doors'),
        action('Door locks','v_toggle_all_doorlocks'), action('Starmap','v_starmap'), action('Radar ping','v_invoke_ping'), action('Scan mode','v_set_scan_mode'), action('Guns mode','v_set_guns_mode'),
    ], [
        value('Speed', F+'speed'), value('Heading', F+'heading'), value('Hull','vehicle.state.health','bar'), value('Hydrogen', F+'hydrogen_fuel','bar'),
        action('Flight ready','v_flightready'), action('Ship power','v_power_toggle'), action('Engines','v_power_toggle_thrusters'), action('Ship lights','v_lights','vehicle.state.lights_enabled'),
        action('Doors','v_toggle_all_doors'), action('Door locks','v_toggle_all_doorlocks'), action('Starmap','v_starmap'), action('Radar ping','v_invoke_ping'),
    ]),
    ('on_foot', 'Personal', [
        value('Health',V+'health.current','bar'), value('Oxygen',V+'oxygen.current','bar'), value('Hydration',V+'thirst.current','bar'), value('Nutrition',V+'hunger.current','bar'), value('Pulse',V+'heart_rate'),
        value('Body temp',V+'body_temperature.current'), value('Breathable air','actor.environment.breathable_atmosphere'), value('Pressure',V+'pressure'), value('Radiation','actor.environment.ambient_radiation_rate'), value('Locomotion','actor.state.locomotion'),
        action('Inventory','pc_pit_inventory'), action('Flashlight','toggle_flashlight'), action('mobiGlas','mobiglas'), action('Helmet','toggleEquipHelmet'), action('Visor wipe','visor_wipe'),
    ], [
        value('Health',V+'health.current','bar'), value('Oxygen',V+'oxygen.current','bar'), value('Hydration',V+'thirst.current','bar'), value('Nutrition',V+'hunger.current','bar'),
        value('Body temp',V+'body_temperature.current'), value('Breathable air','actor.environment.breathable_atmosphere'), value('Radiation','actor.environment.ambient_radiation_rate'), action('Inventory','pc_pit_inventory'),
        action('Flashlight','toggle_flashlight'), action('mobiGlas','mobiglas'), action('Helmet','toggleEquipHelmet'), action('Visor wipe','visor_wipe'),
    ]),
    ('eva', 'EVA', [
        value('Health',V+'health.current','bar'), value('Oxygen',V+'oxygen.current','bar'), value('Hydration',V+'thirst.current','bar'), value('Body temp',V+'body_temperature.current'), value('Pulse',V+'heart_rate'),
        value('Breathable air','actor.environment.breathable_atmosphere'), value('Pressure',V+'pressure'), value('Gravity',V+'gravity'), value('Radiation','actor.environment.ambient_radiation_rate'), value('Outside temp','actor.environment.external_temperature'),
        action('Inventory','pc_pit_inventory'), action('Flashlight','toggle_flashlight'), action('mobiGlas','mobiglas'), action('Helmet','toggleEquipHelmet'), action('Visor wipe','visor_wipe'),
    ], [
        value('Health',V+'health.current','bar'), value('Oxygen',V+'oxygen.current','bar'), value('Body temp',V+'body_temperature.current'), value('Breathable air','actor.environment.breathable_atmosphere'),
        value('Pressure',V+'pressure'), value('Gravity',V+'gravity'), value('Radiation','actor.environment.ambient_radiation_rate'), action('Inventory','pc_pit_inventory'),
        action('Flashlight','toggle_flashlight'), action('mobiGlas','mobiglas'), action('Helmet','toggleEquipHelmet'), action('Visor wipe','visor_wipe'),
    ]),
    ('contracts', 'Contracts', [
        value('Contract',C+'title'), value('Objective',C+'current_objective.text'), value('Contract giver',C+'giver_name'), value('Completed',C+'objectives_completed'), value('Objectives',C+'objectives_total'),
        value('Jurisdiction','actor.state.location.jurisdiction.display_name'), value('Armistice','actor.state.location.armistice_zone'), value('CrimeStat','actor.state.crime_stat'), value('aUEC','actor.state.uec_balance'), value('Contracts','vmfd.contracts.count'),
        action('Starmap','v_starmap'), action('mobiGlas','mobiglas'), action('Greet','emote_greet'), action('Salute','emote_salute'), action('Wave','emote_wave'),
    ], [
        value('Contract',C+'title'), value('Objective',C+'current_objective.text'), value('Jurisdiction','actor.state.location.jurisdiction.display_name'), value('CrimeStat','actor.state.crime_stat'),
        value('aUEC','actor.state.uec_balance'), value('Armistice','actor.state.location.armistice_zone'), value('Completed',C+'objectives_completed'), action('Starmap','v_starmap'),
        action('mobiGlas','mobiglas'), action('Greet','emote_greet'), action('Salute','emote_salute'), action('Wave','emote_wave'),
    ]),
    ('menu', 'Diagnostics', [
        value('FPS',D+'fps'), value('Server FPS',D+'server.fps'), value('Ping',D+'network.ping_ms'), value('Packet loss',D+'network.packet_loss_percent'), value('Shard',D+'shard_name'),
        value('CPU load','vmfd.pc.cpu_percent','bar'), value('GPU load','vmfd.pc.gpu_percent','bar'), value('RAM','vmfd.pc.ram_percent','bar'), value('VRAM','vmfd.pc.vram_percent','bar'), value('Frame time',D+'frame_time_ms'),
        value('Cool warning',W+'cool'), value('Power warning',W+'pwr'), value('Missile warn',W+'misl'), value('Shield warning',W+'shld'), value('Thruster warn',W+'thr'),
    ], [
        value('FPS',D+'fps'), value('Server FPS',D+'server.fps'), value('Ping',D+'network.ping_ms'), value('Packet loss',D+'network.packet_loss_percent'),
        value('CPU load','vmfd.pc.cpu_percent','bar'), value('GPU load','vmfd.pc.gpu_percent','bar'), value('RAM','vmfd.pc.ram_percent','bar'), value('VRAM','vmfd.pc.vram_percent','bar'),
        value('Cool warning',W+'cool'), value('Power warning',W+'pwr'), value('Missile warn',W+'misl'), value('Shield warning',W+'shld'),
    ]),
]

# Dial configurations for 2-dial (Live S) vs 6-dial (CT, Live, Razer Stream Controller) devices.
DIALS_2 = [
    ('Flight dials', [
        ('Speed limiter','v_ifcs_speed_limiter_up','v_ifcs_speed_limiter_down',action('Speed limiter','v_ifcs_speed_limiter_toggle',S+'ifcs_speed_limiter.enabled')),
        ('Operator mode','v_operator_mode_cycle_forward','v_operator_mode_cycle_back',local_action('Auto follow','toggle_auto_follow')),
    ]),
    ('Scanning dials', [
        ('Scan focus','v_inc_scan_focus_level','v_dec_scan_focus_level',action('Scan focus','v_scanning_trigger_scan','vmfd.can.scanning')),
        ('Operator mode','v_operator_mode_cycle_forward','v_operator_mode_cycle_back',local_action('Auto follow','toggle_auto_follow')),
    ]),
    ('Industry dials', [
        ('Tractor range','tractor_beam_vehicle_increase_distance','tractor_beam_vehicle_decrease_distance',action('Tractor range','v_set_salvage_mode','vmfd.can.tractor')),
        ('Beam spacing','v_salvage_increase_beam_spacing','v_salvage_decrease_beam_spacing',local_action('Auto follow','toggle_auto_follow')),
    ]),
    ('Power dials', [
        ('Engine power','v_power_set_thrusters_on','v_power_set_thrusters_off',action('Engine power','v_power_toggle_thrusters',P+'engines')),
        ('Shield power','v_power_set_shields_on','v_power_set_shields_off',local_action('Auto follow','toggle_auto_follow')),
    ]),
]

DIALS_6 = [
    ('Main dials', [
        ('Speed limiter','v_ifcs_speed_limiter_up','v_ifcs_speed_limiter_down',action('Speed limiter','v_ifcs_speed_limiter_toggle',S+'ifcs_speed_limiter.enabled')),
        ('Operator mode','v_operator_mode_cycle_forward','v_operator_mode_cycle_back',local_action('Auto follow','toggle_auto_follow')),
        ('Scan focus','v_inc_scan_focus_level','v_dec_scan_focus_level',action('Scan focus','v_scanning_trigger_scan','vmfd.can.scanning')),
        ('Tractor range','tractor_beam_vehicle_increase_distance','tractor_beam_vehicle_decrease_distance',action('Tractor range','v_set_salvage_mode','vmfd.can.tractor')),
        ('Engine power','v_power_set_thrusters_on','v_power_set_thrusters_off',action('Engine power','v_power_toggle_thrusters',P+'engines')),
        ('Shield power','v_power_set_shields_on','v_power_set_shields_off',action('Shield power','v_power_toggle_shields',P+'shield_generators')),
    ]),
    ('Industry dials', [
        ('Beam spacing','v_salvage_increase_beam_spacing','v_salvage_decrease_beam_spacing',action('Beam axis','v_salvage_toggle_beam_spacing_axis','vmfd.can.salvage')),
        ('Operator mode','v_operator_mode_cycle_forward','v_operator_mode_cycle_back',local_action('Auto follow','toggle_auto_follow')),
        ('Scan focus','v_inc_scan_focus_level','v_dec_scan_focus_level',action('Scan focus','v_scanning_trigger_scan','vmfd.can.scanning')),
        ('Tractor range','tractor_beam_vehicle_increase_distance','tractor_beam_vehicle_decrease_distance',action('Tractor range','v_set_salvage_mode','vmfd.can.tractor')),
        ('Speed limiter','v_ifcs_speed_limiter_up','v_ifcs_speed_limiter_down',action('Speed limiter','v_ifcs_speed_limiter_toggle',S+'ifcs_speed_limiter.enabled')),
        ('Shield power','v_power_set_shields_on','v_power_set_shields_off',action('Shield power','v_power_toggle_shields',P+'shield_generators')),
    ]),
]

QUICK_4 = [
    local_action('Auto', 'jump_auto'),
    local_action('Combat', 'jump_combat'),
    local_action('Mining', 'jump_mining'),
    local_action('Personal', 'jump_on_foot'),
]

QUICK_8 = [
    local_action('Auto', 'jump_auto'),
    local_action('Flight', 'jump_flight'),
    local_action('Pre-flight', 'jump_preflight'),
    local_action('Navigation', 'jump_quantum'),
    local_action('Combat', 'jump_combat'),
    local_action('Mining', 'jump_mining'),
    local_action('Salvage', 'jump_salvage'),
    local_action('Personal', 'jump_on_foot'),
]

# Physical bottom-row square buttons on Loupedeck CT (always accessible regardless of touch page).
CT_SQUARE = [
    local_action('Auto follow', 'toggle_auto_follow'),
    action('Flight ready', 'v_flightready'),
    action('Landing gear', 'v_toggle_landing_system'),
    action('Master mode', 'v_master_mode_cycle'),
    action('VTOL', 'v_vtol_toggle'),
    action('Coupled', 'v_ifcs_vector_decoupling_toggle'),
    action('Doors', 'v_toggle_all_doors'),
    action('Door locks', 'v_toggle_all_doorlocks'),
    action('Ship lights', 'v_lights', 'vehicle.state.lights_enabled'),
    action('ATC request', 'v_atc_request'),
    action('Starmap', 'v_starmap'),
    action('Radar ping', 'v_invoke_ping'),
]

DEVICES = [
    dict(key='ct', device='Loupedeck20', name='Loupedeck CT', filename='VerseMFD-StarCitizen-CT.lp5',
         touch_count=12, prefix='vpage12', dials=DIALS_6, quick=QUICK_8, square=CT_SQUARE, slot14_toggle=False),
    dict(key='live', device='Loupedeck30', name='Loupedeck Live', filename='VerseMFD-StarCitizen-Live.lp5',
         touch_count=12, prefix='vpage12', dials=DIALS_6, quick=QUICK_8, square=None, slot14_toggle=False),
    dict(key='razersc', device='Loupedeck40', name='Razer Stream Controller', filename='VerseMFD-StarCitizen-RazerSC.lp5',
         touch_count=12, prefix='vpage12', dials=DIALS_6, quick=QUICK_8, square=None, slot14_toggle=False),
    dict(key='lives', device='Loupedeck50', name='Loupedeck Live S', filename='VerseMFD-StarCitizen-LiveS.lp5',
         touch_count=15, prefix='vpage', dials=DIALS_2, quick=QUICK_4, square=None, slot14_toggle=False),
    dict(key='razerscx', device='Loupedeck60', name='Razer Stream Controller X', filename='VerseMFD-StarCitizen-RazerSCX.lp5',
         touch_count=15, prefix='vpage', dials=[], quick=[], square=None, slot14_toggle=True),
]

PARAM_TYPE = 'Loupedeck.ActionEditorActionParameters, PluginApi'
DICT_TYPE = 'Loupedeck.StringDictionaryNoCase, PluginApi'
SERVICE = 'Loupedeck.Service.'
LOUPESERVICE = ', LoupedeckService'


def typ(name):
    return SERVICE + name + LOUPESERVICE


def typed(type_name, **fields):
    return {'$type': typ(type_name), **fields}


def validate_mapping(mapping):
    press = mapping['press']
    if press != '_none' and not press.startswith('l:') and press not in ACTIONS:
        raise ValueError(f'Unknown action: {press}')
    show = mapping['show']
    if show not in ('_auto', 'none') and show not in VALUES:
        raise ValueError(f'Unknown telemetry path: {show}')
    if mapping['style'] != '_auto' and show not in VALUES:
        raise ValueError(f'Explicit style needs telemetry: {mapping}')


def parameters(mapping):
    validate_mapping(mapping)
    return dict(search='', press=mapping['press'], pressKeys='', hold='', label=mapping['label'],
                show=mapping['show'], **{'as':mapping['style']}, min='', max='', icon='_auto', svg='', theme='_auto')


def button(press=None):
    return typed('ProfileLayoutButton', pressAction=press, fnPressAction=None)


def encoder(press=None, rotate=None):
    return typed('ProfileLayoutEncoder', pressAction=press, fnPressAction=None, rotateAction=rotate, fnRotateAction=None)


def page(kind, name, controls, display=None, description=None):
    return typed('ProfileLayout'+kind+'Page', name=ident(name), displayName=display or '', description=description,
                 controls=controls, dynamicPageName=None, dynamicPagePluginName=None, dynamicPageNumber=0)


def build_device_profile(cfg):
    profile_actions = {}

    def add_profile_action(mapping, rotary=None, display_label=None):
        params = parameters(mapping)
        template = 'VerseMFDKey'
        if rotary:
            template = 'VerseMFDDial'
            right, left = ('g:' + r for r in rotary)
            if right not in ACTIONS or left not in ACTIONS:
                raise ValueError(f'Unknown rotary actions {right}, {left}')
            params.update(right=right, rightKeys='', left=left, leftKeys='')
        action_id = '$@Generic___@ProfileAction___' + ident(template + json.dumps(params, sort_keys=True))
        if action_id not in profile_actions:
            common = dict(isCommand=not rotary, name=action_id, templateActionName=f'${PLUGIN}___{template}',
                actionParameters={'$type': PARAM_TYPE, 'parameters': {'$type': DICT_TYPE, **params}, 'count': len(params)},
                displayName=display_label or mapping['label'], description='VerseMFD live telemetry and Star Citizen actions.',
                groupName='', superGroupName=PLUGIN.lower(), isProfileAction=True, isMultiState=False)
            if rotary:
                profile_actions[action_id] = typed('ApplicationProfileAdjustment', **common, hasReset=False, resetCommandName=None)
            else:
                profile_actions[action_id] = typed('ApplicationProfileCommand', **common, isResetCommand=False, adjustmentName=None, states=None)
        return action_id

    page_count = len(LOGICAL_PAGES)
    tc = cfg['touch_count']
    prefix = cfg['prefix']
    # Keep Live S IDs identical to previous releases; namespace other devices by key.
    ns = '' if cfg['key'] == 'lives' else cfg['key'] + ':'

    touch_pages = []
    for p in range(page_count):
        slots = []
        for s in range(tc):
            if cfg['slot14_toggle'] and s == tc - 1:
                m = local_action('Auto follow', 'toggle_auto_follow')
            else:
                m = local_action(f'P{p + 1} · {s + 1}', f'{prefix}_{p}_slot_{s}')
            slots.append(button(add_profile_action(m)))
        touch_pages.append(page('Button', f'{ns}vtouch:Page {p + 1}', slots, f'Page {p + 1}', f'VerseMFD Page {p + 1}'))

    encoder_pages = []
    if cfg['dials']:
        for name, dials in cfg['dials']:
            controls = []
            for label, right, left, press_mapping in dials:
                rotate_mapping = dict(press_mapping, label=label)
                controls.append(encoder(add_profile_action(press_mapping), add_profile_action(rotate_mapping, (right, left), display_label=label)))
            while len(controls) < 6:
                controls.append(encoder())
            encoder_pages.append(page('Encoder', f'{ns}encoder:{name}', controls, name, 'VerseMFD ' + name))
    else:
        encoder_pages.append(page('Encoder', f'{ns}encoder:empty', [encoder() for _ in range(6)], 'Dials', 'No physical dials'))

    # Logitech's host requires a valid wheel page even on devices without a physical wheel.
    clock_wheel = typed('ProfileLayoutWheelPage', name=ident(f'{ns}wheel:clock'), displayName='Clock', description=None,
                        templateName='WheelToolAnalogClock', parameters={'$type': DICT_TYPE,
                        'actions': '$@Generic___@ButtonClock', 'adjustment': '$@Generic___@MouseWheel'})
    wheel_pages = [clock_wheel]

    workspace_id = ident(f'{ns}workspace')
    workspace = typed('ProfileLayoutWorkspace20', name=workspace_id, displayName='VerseMFD Star Citizen',
        description='16 circular auto-follow and swipeable role pages',
        touchPageNames=[p['name'] for p in touch_pages],
        encoderPageNames=[p['name'] for p in encoder_pages],
        wheelPageNames=[p['name'] for p in wheel_pages], activationActions=[])
    mode = typed('ProfileLayoutMode20', deviceType=cfg['device'], modeName='main', parentModeName=None,
        actions=None, dynamicButtonPages=None, dynamicEncoderPages=None,
        touchPages=touch_pages, encoderPages=encoder_pages, wheelPages=wheel_pages,
        workspaces=[workspace], homeWorkspaceName=workspace_id)

    quick_controls = [button(add_profile_action(m)) for m in cfg['quick']]
    while len(quick_controls) < 8:
        quick_controls.append(button())

    square_controls = [button(add_profile_action(m)) for m in (cfg['square'] or [])]
    while len(square_controls) < 12:
        square_controls.append(button())

    layout = typed('ProfileLayout20', deviceType=cfg['device'], profileFlags='None', layoutModes=[mode],
        roundPage=page('Button', f'{ns}round', quick_controls),
        squarePage=page('Button', f'{ns}square', square_controls))

    profile_id = ident(f'{ns}profile')
    package_id = ident(f'{ns}package')
    display_name = f"VerseMFD · Star Citizen ({cfg['name']})" if cfg['key'] != 'lives' else 'VerseMFD · Star Citizen Live S'
    profile = typed('ApplicationProfile', name=profile_id, profileFlags='None', displayName=display_name,
        description=f"VerseMFD 16 circular auto-follow role pages for {cfg['name']}",
        deviceType=cfg['device'], applicationName='starcitizen', nativePluginName=None, hasNativePlugin=False,
        additionalNativePluginNames=['DefaultWin', PLUGIN],
        lastModifiedTimeUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        profileSettings={'$type': 'Loupedeck.DictionaryNoCase`1[[System.String, System.Private.CoreLib]], PluginApi',
                         'hiddenPluginNames': 'Discord,MicrosoftTeams,ObsStudio,Twitch,VSCode'},
        actionImages90=None, actionImages60=None, wheelImages=None, actionColors=None,
        layout=layout, macroCommands=[], macroAdjustments=[], profileCommands=[], profileAdjustments=[],
        conversionHistory='', packageName=package_id, packageVersion=PROFILE_VERSION,
        profileActions=list(profile_actions.values()))
    application = typed('SupportedApplicationInfo', name='starcitizen', displayName='Star Citizen',
        description=None, deviceType=cfg['device'], nativePluginName=None, hasNativePlugin=False,
        processOrBundleName='starcitizen',
        modes=[typed('ApplicationMode', name='main', parentModeName=None, displayName='Main')],
        defaultProfileName=profile_id, isEnabled=True)

    for p in touch_pages:
        assert len(p['controls']) == tc
        for c in p['controls']:
            assert c['pressAction'] in profile_actions
    for p in encoder_pages:
        assert len(p['controls']) == 6
        for c in p['controls']:
            if c['rotateAction']:
                assert c['rotateAction'] in profile_actions and not profile_actions[c['rotateAction']]['isCommand']
                assert c['pressAction'] in profile_actions and profile_actions[c['pressAction']]['isCommand']
    assert len(set(p['name'] for p in touch_pages)) == page_count
    assert mode['wheelPages'] and workspace['wheelPageNames'] == [p['name'] for p in mode['wheelPages']]

    metadata = f'type: Profile5\nname: {package_id}\ndisplayName: {display_name}\nversion: {PROFILE_VERSION}\n'
    icon_path = MODULE_ROOT / 'plugin' / 'metadata' / 'Icon256x256.png'
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    path = DIST_DIR / cfg['filename']
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('ApplicationInfo.json', json.dumps(application, ensure_ascii=False, indent=2))
        archive.writestr('ProfileInfo.json', json.dumps(profile, ensure_ascii=False, indent=2))
        if icon_path.exists():
            archive.write(icon_path, 'ApplicationIcon.png')
        archive.writestr('metadata/LoupedeckPackage.yaml', metadata)
        archive.writestr('metadata/AdvancedInfo.json', json.dumps({'additionalPluginNames': [PLUGIN]}))
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
    print(f"Generated {path.name} ({cfg['device']} / {cfg['name']}): {page_count} pages x {tc} slots, {len(profile_actions)} distinct actions")


def export_auto_pages():
    pages_map = {}
    order_list = []

    def encode_slots(mappings, expected_len):
        assert len(mappings) == expected_len
        out = []
        for m in mappings:
            validate_mapping(m)
            slot = {'label': m['label']}
            if m['press'] != '_none':
                slot['press'] = m['press']
            if m['show'] != '_auto':
                slot['show'] = m['show']
            if m['style'] != '_auto':
                slot['as'] = m['style']
            out.append(slot)
        return out

    for state_id, state_title, slots15, slots12 in LOGICAL_PAGES:
        order_list.append(state_id)
        pages_map[state_id] = {
            'title': state_title,
            'slots': encode_slots(slots15, 15),
            'slots12': encode_slots(slots12, 12),
        }

    auto_pages_path = MODULE_ROOT / 'auto-pages.json'
    auto_pages_path.write_text(
        json.dumps({'order': order_list, 'pages': pages_map}, ensure_ascii=False, separators=(',', ':')) + '\n',
        encoding='utf-8',
    )
    print(f'Generated {auto_pages_path.name}: {len(order_list)} states (15-key & 12-key grids, {auto_pages_path.stat().st_size} bytes)')


def write_profile_docs():
    md = [
        '# VerseMFD Star Citizen Loupedeck Profiles',
        '',
        'All five Loupedeck CT-family devices are supported with 16 circular, offset-aware **Auto Follow** role pages:',
        '',
        '| Device | Profile file | Touch grid | Dials | Quick buttons | Auto Follow toggle |',
        '| --- | --- | --- | --- | --- | --- |',
        '| **Loupedeck CT** | `VerseMFD-StarCitizen-CT.lp5` | 4×3 (12) | 6 dials (2 pages) | 8 round + 12 square | Dial 2 push or Square 1 |',
        '| **Loupedeck Live** | `VerseMFD-StarCitizen-Live.lp5` | 4×3 (12) | 6 dials (2 pages) | 8 round | Dial 2 push |',
        '| **Razer Stream Controller** | `VerseMFD-StarCitizen-RazerSC.lp5` | 4×3 (12) | 6 dials (2 pages) | 8 round | Dial 2 push |',
        '| **Loupedeck Live S** | `VerseMFD-StarCitizen-LiveS.lp5` | 5×3 (15) | 2 dials (4 pages) | 4 round | Bottom dial push |',
        '| **Razer Stream Controller X** | `VerseMFD-StarCitizen-RazerSCX.lp5` | 5×3 (15) | — | — | Bottom-right key (slot 15) |',
        '',
        '## Offset-Aware Auto Follow',
        '',
        'Swipe manually to any page at any time. `Bridge.cs` tracks which physical page is currently on screen, and whenever your Star Citizen player state changes while **Auto Follow** is enabled, the circular offset aligns to your current page so the screen you are looking at switches to the matching state layout with zero drift.',
        '',
    ]
    for _, title, slots15, _ in LOGICAL_PAGES:
        md += [f'## {title}', '', '| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |', '|---|---|---|---|---|']
        for i in range(0, 15, 5):
            md.append('| ' + ' | '.join(m['label'] for m in slots15[i:i + 5]) + ' |')
        md.append('')
    md += ['## Dials (Live S — 2 dials)', '', '| Page | Dial | Right | Left | Press |', '|---|---|---|---|---|']
    for name, dials in DIALS_2:
        for label, right, left, pm in dials:
            pdesc = 'Toggle Auto Follow / Manual' if pm['press'] == 'l:toggle_auto_follow' else ACTIONS[pm['press']][1]
            md.append(f'| {name} | {label} | {ACTIONS["g:"+right][1]} | {ACTIONS["g:"+left][1]} | {pdesc} |')
    md += ['', '## Dials (CT / Live / Razer Stream Controller — 6 dials)', '', '| Page | Dial | Right | Left | Press |', '|---|---|---|---|---|']
    for name, dials in DIALS_6:
        for label, right, left, pm in dials:
            pdesc = 'Toggle Auto Follow / Manual' if pm['press'] == 'l:toggle_auto_follow' else ACTIONS[pm['press']][1]
            md.append(f'| {name} | {label} | {ACTIONS["g:"+right][1]} | {ACTIONS["g:"+left][1]} | {pdesc} |')
    (ROOT / 'PROFILE.md').write_text('\n'.join(md) + '\n', encoding='utf-8')


if __name__ == '__main__':
    export_auto_pages()
    for cfg in DEVICES:
        build_device_profile(cfg)
    write_profile_docs()
