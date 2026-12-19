"""Build the curated Loupedeck icon bundle (`icons-bundle.json`) from `icons/`.

Validates every built-in Lucide icon against `profiles/catalog.json` and every
bundled MDI / FontAwesome SVG against `icons/`, normalizing non-Lucide SVGs to
`fill="currentColor"` so VerseMFD themes colorize them cleanly.
"""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = ROOT / 'icons' if (ROOT / 'icons').is_dir() else ROOT.parent.parent / 'icons'
CATALOG = json.loads((ROOT / 'profiles' / 'catalog.json').read_text(encoding='utf-8-sig'))
BUILTIN_LUCIDE = set(CATALOG['icons'])

# Telemetry state -> icon mappings for dynamic state-driven action buttons.
# Unprefixed names are VerseMFD built-in Lucide IDs; `mdi:` / `fa:` are bundled inline SVGs.
STATE_ICONS = {
    'vehicle.state.flight.state.gear': {
        'DEPLOYED': 'plane-landing',
        'RETRACTED': 'plane-takeoff',
        'DEPLOYING': 'arrow-up-down',
        'RETRACTING': 'arrow-up-down',
        '_default': 'plane-landing',
    },
    'vehicle.state.flight.state.vtol': {
        'DEPLOYED': 'mdi:helicopter',
        'RETRACTED': 'plane',
        'DEPLOYING': 'arrow-up-down',
        'RETRACTING': 'arrow-up-down',
        '_default': 'mdi:helicopter',
    },
    'vehicle.state.flight.state.transformation': {
        'DEPLOYED': 'mdi:arrow-expand-all',
        'RETRACTED': 'mdi:arrow-collapse-all',
        'DEPLOYING': 'arrow-up-down',
        'RETRACTING': 'arrow-up-down',
        '_default': 'mdi:arrow-expand-all',
    },
    'vehicle.state.lights_enabled': {
        'true': 'lightbulb',
        'false': 'lightbulb-off',
        '_default': 'lightbulb',
    },
    'vehicle.state.doors.open_state': {
        'OPENED': 'door-open',
        'CLOSED': 'door-closed',
        '_default': 'door-closed',
    },
    'vehicle.state.doors.lock_state': {
        'LOCKED': 'lock',
        'UNLOCKED': 'lock-open',
        '_default': 'lock',
    },
    'vehicle.state.master_mode.mode': {
        'NAVIGATION': 'compass',
        'SCM': 'crosshair',
        'STEALTH': 'eye-off',
        '_default': 'compass',
    },
    'vehicle.state.quantum_travel.state': {
        'TRAVELING': 'mdi:rocket-launch',
        'ALIGNING': 'orbit',
        'COOLDOWN': 'timer',
        'IDLE': 'mdi:rocket-outline',
        'OFF': 'mdi:rocket-outline',
        '_default': 'orbit',
    },
    'vehicle.state.master_mode.spooled': {
        'true': 'orbit',
        'false': 'mdi:rocket-outline',
        '_default': 'orbit',
    },
    'actor.state.operator_mode': {
        'FLIGHT': 'plane',
        'COMBAT': 'crosshair',
        'SCANNING': 'scan',
        'QUANTUM_NAVIGATION': 'orbit',
        'MINING': 'pickaxe',
        'SALVAGE': 'wrench',
        'REFUEL': 'fuel',
        '_default': 'sliders-horizontal',
    },
    'vehicle.state.power.powerplants': {
        'true': 'power',
        'false': 'fa:power-off',
        '_default': 'power',
    },
    'vehicle.state.power.engines': {
        'true': 'mdi:engine',
        'false': 'mdi:engine-off',
        '_default': 'mdi:engine',
    },
    'vehicle.state.power.shield_generators': {
        'true': 'shield-check',
        'false': 'shield-off',
        '_default': 'shield',
    },
    'vehicle.state.power.weapons': {
        'true': 'crosshair',
        'false': 'mdi:crosshairs-off',
        '_default': 'crosshair',
    },
    'vehicle.state.flight.settings.ifcs_coupled.enabled': {
        'true': 'link',
        'false': 'fa:unlink',
        '_default': 'link',
    },
    'vehicle.state.flight.settings.ifcs_speed_limiter.enabled': {
        'true': 'mdi:speedometer-slow',
        'false': 'mdi:speedometer',
        '_default': 'mdi:speedometer',
    },
    'vehicle.state.flight.settings.ifcs_g_safe.enabled': {
        'true': 'shield-check',
        'false': 'shield-off',
        '_default': 'shield-check',
    },
    'vehicle.state.flight.settings.ifcs_proximity_assist.enabled': {
        'true': 'mdi:motion-sensor',
        'false': 'mdi:motion-sensor-off',
        '_default': 'mdi:motion-sensor',
    },
    'vehicle.state.flight.settings.ifcs_core.enabled': {
        'true': 'cpu',
        'false': 'zap-off',
        '_default': 'cpu',
    },
    'vehicle.state.flight.settings.ifcs_stability.enabled': {
        'true': 'mdi:scale-balance',
        'false': 'mdi:vibrate-off',
        '_default': 'mdi:scale-balance',
    },
    'vehicle.state.flight.settings.ifcs_esp.enabled': {
        'true': 'target',
        'false': 'mdi:crosshairs-off',
        '_default': 'target',
    },
    'vehicle.state.flight.settings.ifcs_command_behaviour.enabled': {
        'true': 'compass',
        'false': 'mdi:compass-off',
        '_default': 'compass',
    },
    'vehicle.state.flight.settings.ifcs_gravity_compensation.enabled': {
        'true': 'mdi:earth',
        'false': 'mdi:vibrate-off',
        '_default': 'mdi:earth',
    },
    'vehicle.state.flight.settings.ifcs_wind_compensation.enabled': {
        'true': 'wind',
        'false': 'mdi:vibrate-off',
        '_default': 'wind',
    },
    'vehicle.state.flight.settings.flight_light_amplification': {
        'true': 'eye',
        'false': 'eye-off',
        '_default': 'eye',
    },
    'weapons.settings.gimbals_locked': {
        'true': 'lock',
        'false': 'mdi:crosshairs-gps',
        '_default': 'mdi:crosshairs-gps',
    },
    'weapons.settings.staggered_fire': {
        'true': 'swords',
        'false': 'sword',
        '_default': 'swords',
    },
    'weapons.settings.precision_lines': {
        'true': 'target',
        'false': 'mdi:crosshairs-off',
        '_default': 'target',
    },
}

# Action ID -> either a static icon ID or {"state": <path> | [<paths>...]} for dynamic switching.
ACTION_ICONS = {
    # Flight
    'g:v_flightready': 'circle-power',
    'g:v_toggle_landing_system': {'state': 'vehicle.state.flight.state.gear'},
    'g:v_master_mode_cycle': {'state': 'vehicle.state.master_mode.mode'},
    'g:v_vtol_toggle': {'state': 'vehicle.state.flight.state.vtol'},
    'g:v_ifcs_vector_decoupling_toggle': {'state': 'vehicle.state.flight.settings.ifcs_coupled.enabled'},
    'g:v_ifcs_speed_limiter_toggle': {'state': 'vehicle.state.flight.settings.ifcs_speed_limiter.enabled'},
    'g:v_ifcs_toggle_gforce_safety': {'state': 'vehicle.state.flight.settings.ifcs_g_safe.enabled'},
    'g:v_ifcs_proximity_assist_toggle': {'state': 'vehicle.state.flight.settings.ifcs_proximity_assist.enabled'},
    # Flight assists
    'g:v_ifcs_core_toggle': {'state': 'vehicle.state.flight.settings.ifcs_core.enabled'},
    'g:v_ifcs_stability_toggle': {'state': 'vehicle.state.flight.settings.ifcs_stability.enabled'},
    'g:v_ifcs_toggle_esp': {'state': 'vehicle.state.flight.settings.ifcs_esp.enabled'},
    'g:v_ifcs_command_toggle': {'state': 'vehicle.state.flight.settings.ifcs_command_behaviour.enabled'},
    'g:v_ifcs_gravity_compensation_toggle': {'state': 'vehicle.state.flight.settings.ifcs_gravity_compensation.enabled'},
    'g:v_ifcs_wind_compensation_toggle': {'state': 'vehicle.state.flight.settings.ifcs_wind_compensation.enabled'},
    'g:v_ifcs_speed_limiter_up': 'mdi:arrow-up-bold',
    'g:v_ifcs_speed_limiter_down': 'mdi:arrow-down-bold',
    'g:v_ifcs_throttle_swap_mode': 'mdi:swap-vertical',
    'g:v_flight_advanced_hud_toggle': 'mdi:monitor-dashboard',
    'g:v_light_amplification_toggle': {'state': 'vehicle.state.flight.settings.flight_light_amplification'},
    'g:v_ifcs_reset_gmeter_max': 'mdi:restore',
    # Navigation
    'g:v_set_quantum_mode': 'orbit',
    'g:v_toggle_qdrive_engagement': {'state': ['vehicle.state.quantum_travel.state', 'vehicle.state.master_mode.spooled']},
    'g:v_master_mode_set_nav': 'compass',
    'g:v_master_mode_set_scm': 'crosshair',
    'g:v_starmap': 'map',
    'g:v_atc_request': 'radio',
    'g:v_toggle_docking_request': 'mdi:space-station',
    'g:v_target_hail': 'mdi:satellite-uplink',
    'g:v_invoke_ping': 'radar',
    # Combat
    'g:v_set_guns_mode': 'crosshair',
    'g:v_weapon_gimbals_state_toggle': {'state': 'weapons.settings.gimbals_locked'},
    'g:v_weapon_staggered_fire_toggle': {'state': 'weapons.settings.staggered_fire'},
    'g:v_weapon_pip_prec_line_toggle': {'state': 'weapons.settings.precision_lines'},
    'g:v_weapon_pip_combination_type_toggle': 'mdi:target-variant',
    'g:v_weapon_pip_toggle_lead_lag': 'mdi:swap-horizontal',
    'g:v_weapon_pip_fade_toggle': 'mdi:eye-outline',
    'g:v_weapon_ui_scale_toggle': 'mdi:monitor-dashboard',
    'g:v_power_toggle_weapons': {'state': 'vehicle.state.power.weapons'},
    'g:v_power_toggle_shields': {'state': 'vehicle.state.power.shield_generators'},
    'g:v_enter_remote_turret_1': 'mdi:numeric-1-box',
    'g:v_enter_remote_turret_2': 'mdi:numeric-2-box',
    'g:v_enter_remote_turret_3': 'mdi:numeric-3-box',
    # Ship systems
    'g:v_power_toggle': {'state': 'vehicle.state.power.powerplants'},
    'g:v_power_toggle_thrusters': {'state': 'vehicle.state.power.engines'},
    'g:v_power_set_thrusters_on': 'mdi:engine',
    'g:v_power_set_thrusters_off': 'mdi:engine-off',
    'g:v_power_set_shields_on': 'shield-check',
    'g:v_power_set_shields_off': 'shield-off',
    'g:v_lights': {'state': 'vehicle.state.lights_enabled'},
    'g:v_toggle_all_doors': {'state': 'vehicle.state.doors.open_state'},
    'g:v_toggle_all_doorlocks': {'state': 'vehicle.state.doors.lock_state'},
    'g:v_toggle_all_portlocks': 'mdi:shield-lock',
    'g:v_transform_cycle': {'state': 'vehicle.state.flight.state.transformation'},
    # Mining & scanning
    'g:v_set_mining_mode': 'pickaxe',
    'g:v_toggle_mining_laser_type': 'mdi:laser-pointer',
    'g:v_mining_use_permanent_modifier': 'mdi:diamond-stone',
    'g:v_mining_use_consumable1': 'mdi:flask',
    'g:v_mining_use_consumable2': 'mdi:flask',
    'g:v_mining_use_consumable3': 'mdi:flask',
    'g:v_set_scan_mode': 'scan',
    'g:v_inc_scan_focus_level': 'mdi:magnify-plus',
    'g:v_dec_scan_focus_level': 'mdi:magnify-minus',
    'g:v_scanning_trigger_scan': 'mdi:magnify-scan',
    'g:v_set_flight_mode': 'plane',
    # Salvage
    'g:v_set_salvage_mode': 'wrench',
    'g:v_salvage_focus_all_heads': 'mdi:arrow-all',
    'g:v_salvage_focus_left': 'mdi:arrow-left-bold',
    'g:v_salvage_focus_right': 'mdi:arrow-right-bold',
    'g:v_salvage_focus_fracture': 'mdi:hammer-wrench',
    'g:v_salvage_focus_disintegrate': 'mdi:auto-fix',
    'g:v_salvage_cycle_modifiers_focused': 'mdi:tune',
    'g:v_salvage_cycle_modifiers_left': 'chevron-left',
    'g:v_salvage_cycle_modifiers_right': 'chevron-right',
    'g:v_salvage_cycle_modifiers_structural': 'layers',
    'g:v_salvage_increase_beam_spacing': 'mdi:arrow-expand-horizontal',
    'g:v_salvage_decrease_beam_spacing': 'mdi:arrow-collapse-horizontal',
    'g:v_salvage_toggle_beam_spacing_axis': 'mdi:axis-arrow',
    'g:v_salvage_toggle_gimbal_mode': 'mdi:crosshairs-gps',
    'g:v_salvage_reset_gimbal': 'mdi:restore',
    # Cargo & support
    'g:v_atc_loading_area_request': 'package',
    'g:tractor_beam_vehicle_increase_distance': 'mdi:magnet-on',
    'g:tractor_beam_vehicle_decrease_distance': 'mdi:magnet',
    'g:v_set_refuel_mode': 'fuel',
    'g:v_open_all_doors': 'door-open',
    'g:v_close_all_doors': 'door-closed',
    'g:v_lock_all_doors': 'lock',
    'g:v_unlock_all_doors': 'lock-open',
    'g:v_lock_all_ports': 'mdi:shield-lock',
    'g:v_unlock_all_ports': 'mdi:shield-lock-open',
    'g:v_lights_on': 'lightbulb',
    'g:v_lights_off': 'lightbulb-off',
    # Personal & social
    'g:pc_pit_inventory': 'briefcase',
    'g:toggle_flashlight': 'mdi:flashlight',
    'g:mobiglas': 'mdi:watch',
    'g:toggleEquipHelmet': 'mdi:racing-helmet',
    'g:visor_wipe': 'mdi:wiper',
    'g:emote_greet': 'mdi:human-greeting',
    'g:emote_salute': 'mdi:hand-okay',
    'g:emote_wave': 'mdi:hand-wave',
    # Operator mode cycling (dials)
    'g:v_operator_mode_cycle_forward': {'state': 'actor.state.operator_mode'},
    'g:v_operator_mode_cycle_back': {'state': 'actor.state.operator_mode'},
    # Extra common actions users may pick manually in Loupedeck
    'g:v_eject': 'octagon-alert',
    'g:v_self_destruct': 'bomb',
    'g:v_ifcs_cruise_mode_toggle': {'state': 'vehicle.state.flight.settings.ifcs_cruise_mode.enabled'},
}

# Add cruise mode dynamic state rule too
STATE_ICONS['vehicle.state.flight.settings.ifcs_cruise_mode.enabled'] = {
    'true': 'mdi:speedometer',
    'false': 'mdi:speedometer-slow',
    '_default': 'mdi:speedometer',
}

# Extra useful icons exposed in the Loupedeck Action Editor dropdown
EXTRA_BUNDLED = [
    'mdi:airplane-landing',
    'mdi:airplane-takeoff',
    'mdi:flashlight-off',
    'mdi:altimeter',
    'mdi:car-door-lock',
    'mdi:car-door-lock-open',
    'fa:helmet-safety',
    'fa:helmet-un',
    'fa:plane-arrival',
    'fa:plane-departure',
]


def load_normalized_svg(icon_id: str) -> str:
    prefix, name = icon_id.split(':', 1)
    folder = {'mdi': 'mdi', 'fa': 'fontawesome'}[prefix]
    svg_path = ICONS_DIR / folder / f'{name}.svg'
    if not svg_path.is_file():
        raise FileNotFoundError(f'Missing icon file for {icon_id}: {svg_path}')
    svg = svg_path.read_text(encoding='utf-8')
    svg = re.sub(r'<!--.*?-->', '', svg, flags=re.S).strip()
    svg = re.sub(r'\s+', ' ', svg)
    # MDI SVGs omit fill="currentColor" (which would default to black on dark themes).
    if prefix == 'mdi' and 'fill=' not in svg:
        svg = svg.replace('<svg ', '<svg fill="currentColor" ', 1)
    return svg


def collect_referenced_ids():
    refs = set(EXTRA_BUNDLED)
    for mapping in STATE_ICONS.values():
        refs.update(mapping.values())
    for spec in ACTION_ICONS.values():
        if isinstance(spec, str):
            refs.add(spec)
    return sorted(refs)


def main():
    refs = collect_referenced_ids()
    svgs = {}
    lucide_used = []
    for icon_id in refs:
        if ':' in icon_id:
            svgs[icon_id] = load_normalized_svg(icon_id)
        else:
            if icon_id not in BUILTIN_LUCIDE:
                raise ValueError(f'Unknown built-in Lucide icon: {icon_id}')
            lucide_used.append(icon_id)

    bundle = {
        'svgs': svgs,
        'states': STATE_ICONS,
        'actions': ACTION_ICONS,
    }
    out_path = ROOT / 'icons-bundle.json'
    out_path.write_text(json.dumps(bundle, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    print(
        f'Built {out_path.name}: {len(svgs)} bundled SVGs, '
        f'{len(lucide_used)} built-in Lucide IDs, '
        f'{len(STATE_ICONS)} dynamic telemetry state rules, '
        f'{len(ACTION_ICONS)} action mappings ({out_path.stat().st_size} bytes)'
    )


if __name__ == '__main__':
    main()
