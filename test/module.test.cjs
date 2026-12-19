const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert/strict');

const root = path.join(__dirname, '..');
const messages = [], pressed = [], turned = [], draws = [], subscriptions = [];
let onLink, onTick, onRefused, onState, onSettings;

const kit = {
  actions: [
    { id: 'g:test', name: 'Test', group: 'Test' },
    { id: 'g:v_toggle_landing_system', name: 'Landing gear', group: 'Flight', shows: 'vehicle.state.flight.state.gear' },
    { id: 'g:v_lights', name: 'Ship lights', group: 'Ship' },
    { id: 'g:v_toggle_all_doors', name: 'Doors', group: 'Doors', shows: 'vehicle.state.doors.open_state' },
    { id: 'g:v_power_toggle_thrusters', name: 'Engines', group: 'Power', shows: 'vehicle.state.power.engines' },
    { id: 'g:v_toggle_qdrive_engagement', name: 'Quantum drive', group: 'Quantum', shows: 'vehicle.state.master_mode.spooled' },
    { id: 'g:v_flightready', name: 'Flight ready', group: 'Flight' },
    { id: 'g:toggle_flashlight', name: 'Flashlight', group: 'Personal' },
  ],
  values: [
    { path: 'ship.speed', type: 'number', name: 'Speed' },
    { path: 'vehicle.state.flight.instruments.speed', type: 'number', name: 'Speed' },
  ],
  icons: ['ship', 'plane-landing', 'plane-takeoff', 'arrow-up-down', 'lightbulb', 'lightbulb-off', 'door-open', 'door-closed', 'orbit', 'circle-power'],
  themes: [{ id: 'default', name: 'Default', modes: ['dark'] }],
};

const store = {};
const vmfd = {
  settings: { theme: 'default', dynamicIcons: 'on' },
  readFile: name => {
    const p = path.join(root, name);
    return fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : null;
  },
  kit: () => kit,
  kitVersion: () => 1,
  setChoices: () => {},
  status: () => {},
  store: { get: k => (k in store ? store[k] : null), set: (k, v) => { store[k] = v; } },
  notice: () => {},
  subscribe: (paths, hz) => subscriptions.push({ paths, hz }),
  onState: f => { onState = f; },
  onSettings: f => { onSettings = f; },
  onLink: f => { onLink = f; },
  onTick: f => { onTick = f; },
  onRefused: f => { onRefused = f; },
  link: { send: m => messages.push(m) },
  describe: () => ({ rotate: 'turn', press: 'press' }),
  tap: s => (pressed.push(s), { ran: true, at: { x: 0, y: 0, w: 144, h: 144 } }),
  turn: s => (turned.push(s), { refused: false }),
  draw: s => {
    draws.push(s);
    const sig = JSON.stringify({ key: s.key, light: s.light, theme: s.theme });
    if (s.since === sig) return { print: sig };
    return { img: 'data:image/png;base64,abc', print: sig };
  },
  log: () => {},
};

let fakeNow = 10000;
const FakeDate = Object.assign(function (...args) { return new Date(...args); }, { now: () => fakeNow });
vm.runInNewContext(fs.readFileSync(path.join(root, 'main.js'), 'utf8'), { vmfd, Date: FakeDate });

// 1. Telemetry subscription & catalog exposure of bundled icons
assert(subscriptions.length === 1 && subscriptions[0].paths.includes('vehicle.state.flight.state.gear'));
onLink({ type: 'open', hello: { plugin: '1.0.0' } });
const listMsg = messages.find(m => m.t === 'lists');
assert(listMsg && listMsg.actions.some(a => a[0] === 'g:test'));
assert(listMsg.actions.some(a => a[0] === 'l:toggle_auto_follow'));
assert(listMsg.icons.includes('mdi:engine') && listMsg.icons.includes('mdi:engine-off'));

const send = data => onLink({ type: 'message', data });
const lastDrawFor = tag => [...draws].reverse().find(d => d.tag === tag);

// 2. Existing core behavior: press, dial ticks, theme, refusal
send({ t: 'appear', ctx: 'key', settings: { press: 'g:test', show: 'ship.speed', label: 'Speed', theme: 'cockpit' } });
send({ t: 'appear', ctx: 'dial', controller: 'Encoder', settings: { right: 'g:test', left: 'k:lalt+down' } });
send({ t: 'down', ctx: 'key' });
send({ t: 'rotate', ctx: 'dial', ticks: -3 });
onTick();
assert.equal(pressed[0].key.press, 'g:test');
assert.equal(turned[0].right, false);
assert.equal(turned[0].steps, 1, 'Multi-tick accelerated dial turn normalized to single step');
assert.equal(turned[0].dial, true);
assert.equal(lastDrawFor('key').theme, 'cockpit');
assert(messages.some(m => m.t === 'image' && m.ctx === 'key'));

// 2b. Dial rate-limiting & coalescing: rapid burst must NOT pile up a backlog
const turnsBefore = turned.length;
for (let i = 0; i < 20; i++) {
  fakeNow += 10;
  send({ t: 'rotate', ctx: 'dial', ticks: -5 });
}
// Latest tick reverses direction before cooldown elapses
fakeNow += 10;
send({ t: 'rotate', ctx: 'dial', ticks: 4 });
assert.equal(turned.length, turnsBefore, 'No extra turns fired during 320 ms cooldown');
onTick();
assert.equal(turned.length, turnsBefore, 'Pending turn waits until 320 ms has elapsed');
fakeNow += 200; // total > 320 ms since first turn
onTick();
assert.equal(turned.length, turnsBefore + 1, 'Exactly 1 coalesced pending turn fires after cooldown');
assert.equal(turned[turned.length - 1].right, true, 'Latest direction wins on reversal');
assert.equal(turned[turned.length - 1].steps, 1);
fakeNow += 1000;
onTick();
assert.equal(turned.length, turnsBefore + 1, 'No further phantom turns after user stops rotating');
onRefused({ tag: 'dial', why: 'test' });
onTick();
assert(draws.some(s => s.tag === 'dial' && s.light && s.light.role === 'danger'));

// 3. Dynamic telemetry-driven icons: landing gear, lights, doors, engines (MDI SVG), quantum multi-path
send({ t: 'appear', ctx: 'gear', settings: { press: 'g:v_toggle_landing_system', label: 'Landing gear' } });
send({ t: 'appear', ctx: 'lights', settings: { press: 'g:v_lights', show: 'vehicle.state.lights_enabled', label: 'Ship lights' } });
send({ t: 'appear', ctx: 'doors', settings: { press: 'g:v_toggle_all_doors', label: 'Doors' } });
send({ t: 'appear', ctx: 'engines', settings: { press: 'g:v_power_toggle_thrusters', label: 'Engines' } });
send({ t: 'appear', ctx: 'qt', settings: { press: 'g:v_toggle_qdrive_engagement', label: 'Quantum drive' } });
send({ t: 'appear', ctx: 'ready', settings: { press: 'g:v_flightready', label: 'Flight ready' } });
send({ t: 'appear', ctx: 'flash', settings: { press: 'g:toggle_flashlight', label: 'Flashlight' } });
send({ t: 'appear', ctx: 'speed', settings: { show: 'vehicle.state.flight.instruments.speed', label: 'Speed' } });
send({ t: 'appear', ctx: 'noicon', settings: { press: 'g:v_toggle_landing_system', icon: 'none', label: 'No icon' } });
send({ t: 'appear', ctx: 'manual', settings: { press: 'g:test', icon: 'mdi:helicopter', label: 'Manual MDI' } });

// Default icons before telemetry arrives
onTick();
assert.equal(lastDrawFor('gear').key.icon, 'plane-landing');
assert.equal(lastDrawFor('ready').key.icon, 'circle-power');
assert(lastDrawFor('flash').key.svg && lastDrawFor('flash').key.svg.includes('fill="currentColor"'));
assert.equal(lastDrawFor('speed').key.icon, undefined, 'Telemetry-only tile must stay uncluttered');
assert.equal(lastDrawFor('speed').key.svg, undefined, 'Telemetry-only tile must stay uncluttered');
assert.equal(lastDrawFor('noicon').key.icon, 'none');
assert(lastDrawFor('manual').key.svg && lastDrawFor('manual').key.svg.includes('<svg'));

// Telemetry state transitions
onState({
  'vehicle.state.flight.state.gear': 'RETRACTED',
  'vehicle.state.lights_enabled': false,
  'vehicle.state.doors.open_state': 'OPENED',
  'vehicle.state.power.engines': false,
  'vehicle.state.quantum_travel.state': 'IDLE',
  'vehicle.state.master_mode.spooled': true,
});
onTick();
assert.equal(lastDrawFor('gear').key.icon, 'plane-takeoff');
assert.equal(lastDrawFor('lights').key.icon, 'lightbulb-off');
assert.equal(lastDrawFor('doors').key.icon, 'door-open');
assert(lastDrawFor('engines').key.svg && lastDrawFor('engines').key.svg.includes('fill="currentColor"'));
const engineOffSvg = lastDrawFor('engines').key.svg;
assert.equal(lastDrawFor('qt').key.icon, 'orbit');

onState({
  'vehicle.state.flight.state.gear': 'DEPLOYING',
  'vehicle.state.lights_enabled': true,
  'vehicle.state.doors.open_state': 'CLOSED',
  'vehicle.state.power.engines': true,
  'vehicle.state.quantum_travel.state': 'TRAVELING',
});
onTick();
assert.equal(lastDrawFor('gear').key.icon, 'arrow-up-down');
assert.equal(lastDrawFor('lights').key.icon, 'lightbulb');
assert.equal(lastDrawFor('doors').key.icon, 'door-closed');
assert(lastDrawFor('engines').key.svg && lastDrawFor('engines').key.svg !== engineOffSvg);
assert(lastDrawFor('qt').key.svg && lastDrawFor('qt').key.svg.includes('<svg'));

onState({ 'vehicle.state.flight.state.gear': 'DEPLOYED' });
onTick();
assert.equal(lastDrawFor('gear').key.icon, 'plane-landing');

// Mode switching via settings ("static" and "off")
vmfd.settings.dynamicIcons = 'static';
onSettings();
onState({ 'vehicle.state.flight.state.gear': 'RETRACTED' });
onTick();
assert.equal(lastDrawFor('gear').key.icon, 'plane-landing', 'Static mode uses default icon');

vmfd.settings.dynamicIcons = 'off';
onSettings();
onTick();
assert.equal(lastDrawFor('gear').key.icon, undefined, 'Off mode leaves icon unset');

vmfd.settings.dynamicIcons = 'on';
onSettings();

// 3b. Auto Follow across all 14 Star Citizen player states + bottom-dial push toggle
send({ t: 'appear', ctx: 'auto0', settings: { press: 'l:auto_slot_0', label: 'Auto 1' } });
send({ t: 'appear', ctx: 'auto5', settings: { press: 'l:auto_slot_5', label: 'Auto 6' } });
send({ t: 'appear', ctx: 'auto10', settings: { press: 'l:auto_slot_10', label: 'Auto 11' } });
send({ t: 'appear', ctx: 'toggle', settings: { press: 'l:toggle_auto_follow', label: 'Auto follow' } });

const stateChecks = [
  [{ 'game.state': 'FRONT_END', 'actor.state.locomotion': 'UNSPECIFIED' }, 'FPS', 'AUTO: Diagnostics'],
  [{ 'game.state': 'IN_GAME', 'actor.state.locomotion': 'ON_FOOT' }, 'Health', 'AUTO: Personal'],
  [{ 'game.state': 'IN_GAME', 'actor.state.locomotion': 'EVA' }, 'Health', 'AUTO: EVA'],
  [{ 'game.state': 'IN_GAME', 'actor.state.locomotion': 'SEATED', 'vehicle.state.type': 'GROUND', 'vmfd.can.flight': false, 'vmfd.can.turret': false }, 'Speed', 'AUTO: Ground vehicle'],
  [{ 'game.state': 'IN_GAME', 'actor.state.locomotion': 'SEATED', 'vehicle.state.type': 'SPACESHIP', 'actor.state.operator_mode': 'TURRET', 'vmfd.can.turret': true, 'vmfd.can.flight': false }, 'Hull', 'AUTO: Turret'],
  [{ 'game.state': 'IN_GAME', 'actor.state.locomotion': 'SEATED', 'vehicle.state.type': 'SPACESHIP', 'actor.state.operator_mode': 'QUANTUM_NAVIGATION', 'vehicle.state.quantum_travel.state': 'OFF', 'vmfd.can.turret': false, 'vmfd.can.flight': true }, 'Quantum mode', 'AUTO: Navigation'],
  [{ 'actor.state.operator_mode': 'MINING' }, 'Mining mode', 'AUTO: Mining'],
  [{ 'actor.state.operator_mode': 'SALVAGE' }, 'Salvage mode', 'AUTO: Salvage'],
  [{ 'actor.state.operator_mode': 'SCANNING' }, 'Scan mode', 'AUTO: Scanning'],
  [{ 'actor.state.operator_mode': 'REFUEL' }, 'Loading area', 'AUTO: Cargo and support'],
  [{ 'actor.state.operator_mode': 'COMBAT' }, 'Hull', 'AUTO: Combat'],
  [{ 'actor.state.operator_mode': 'FLIGHT', 'vmfd.can.flight': false, 'vmfd.can.turret': false }, 'Ship power', 'AUTO: Ship systems'],
  [{ 'actor.state.operator_mode': 'FLIGHT', 'vmfd.can.flight': true, 'vehicle.state.flight.state.is_landed': true, 'vehicle.state.power.powerplants': true }, 'Flight ready', 'AUTO: Pre-flight'],
  [{ 'vehicle.state.flight.state.is_landed': false, 'actor.state.operator_mode': 'FLIGHT' }, 'Speed', 'AUTO: Flight'],
];
for (const [patch, expectedSlot0Label, expectedToggleLabel] of stateChecks) {
  onState(patch);
  onTick();
  assert.equal(lastDrawFor('auto0').key.label, expectedSlot0Label, `slot 0 mismatch for ${expectedToggleLabel}`);
  assert.equal(lastDrawFor('toggle').key.label, expectedToggleLabel);
  assert.equal(lastDrawFor('toggle').key.icon, 'radar');
}

// Tapping an Auto slot dispatches the live state's real game action (Flight slot 5 = Flight ready)
const pressCountBefore = pressed.length;
send({ t: 'down', ctx: 'auto5' });
assert.equal(pressed.length, pressCountBefore + 1);
assert.equal(pressed[pressed.length - 1].key.press, 'g:v_flightready');

// Pressing bottom dial toggles Auto Follow -> Manual lock (stays on Flight even if player exits to ON_FOOT)
send({ t: 'down', ctx: 'toggle' });
assert.equal(store.autoFollow, false);
onState({ 'actor.state.locomotion': 'ON_FOOT' });
onTick();
assert.equal(lastDrawFor('auto0').key.label, 'Speed', 'Manual mode keeps page locked on Flight');
assert.equal(lastDrawFor('toggle').key.label, 'MANUAL: Flight');
assert.equal(lastDrawFor('toggle').key.icon, 'lock');

// Pressing bottom dial again re-enables Auto Follow and immediately snaps to live ON_FOOT (Personal)
send({ t: 'down', ctx: 'toggle' });
assert.equal(store.autoFollow, true);
onTick();
assert.equal(lastDrawFor('auto0').key.label, 'Health', 'Re-enabling Auto Follow snaps to current ON_FOOT state');
assert.equal(lastDrawFor('toggle').key.label, 'AUTO: Personal');
assert.equal(lastDrawFor('toggle').key.icon, 'radar');

// 3c. Offset-aware circular virtual pages: manual swipes MUST NOT cause offset drift on state change
send({ t: 'appear', ctx: 'vp0', settings: { press: 'l:vpage_0_slot_0', label: 'P1 · 1' } });
send({ t: 'appear', ctx: 'vp3', settings: { press: 'l:vpage_3_slot_0', label: 'P4 · 1' } });
send({ t: 'appear', ctx: 'vp5', settings: { press: 'l:vpage_5_slot_0', label: 'P6 · 1' } });
send({ t: 'appear', ctx: 'jumpCombat', settings: { press: 'l:jump_combat', label: 'Combat' } });

// Start on physical page 0 in Flight
send({ t: 'page', page: 0 });
onState({ 'game.state': 'IN_GAME', 'actor.state.locomotion': 'SEATED', 'vehicle.state.type': 'SPACESHIP', 'actor.state.operator_mode': 'FLIGHT', 'vehicle.state.flight.state.is_landed': false, 'vmfd.can.flight': true });
onTick();
assert.equal(lastDrawFor('vp0').key.label, 'Speed', 'Physical page 0 shows Flight');

// User manually swipes 3 pages right -> physical page 3 (Navigation = index 3 after Flight)
send({ t: 'page', page: 3 });
onTick();
assert.equal(lastDrawFor('vp3').key.label, 'Quantum mode', 'Swiping 3 pages right from Flight lands on Navigation');

// State changes to ON_FOOT while user is STILL on physical page 3 -> physical page 3 MUST snap to Personal (zero drift!)
onState({ 'actor.state.locomotion': 'ON_FOOT' });
onTick();
assert.equal(lastDrawFor('vp3').key.label, 'Health', 'Physical page 3 snaps to Personal with zero drift');
assert.equal(lastDrawFor('toggle').key.label, 'AUTO: Personal');

// User swipes 2 more pages right -> physical page 5 (Contracts = 2 pages after Personal)
send({ t: 'page', page: 5 });
onTick();
assert.equal(lastDrawFor('vp5').key.label, 'Contract', 'Swiping 2 pages right from Personal lands on Contracts');

// Player hops into pilot seat (landed) while on physical page 5 -> physical page 5 snaps to Pre-flight!
onState({ 'actor.state.locomotion': 'SEATED', 'vehicle.state.flight.state.is_landed': true });
onTick();
assert.equal(lastDrawFor('vp5').key.label, 'Flight ready', 'Physical page 5 snaps to Pre-flight with zero drift');

// Quick-jump Combat button updates the CURRENT physical page (page 5) directly to Combat
send({ t: 'down', ctx: 'jumpCombat' });
onTick();
assert.equal(lastDrawFor('vp5').key.label, 'Hull', 'Quick jump sets current physical page to Combat');

// 3d. 12-key (4x3) virtual pages (CT / Live / Razer Stream Controller) + 8-button quick jumps
send({ t: 'appear', ctx: 'vp12_5_0', settings: { press: 'l:vpage12_5_slot_0', label: 'P6 · 1' } });
send({ t: 'appear', ctx: 'vp12_5_11', settings: { press: 'l:vpage12_5_slot_11', label: 'P6 · 12' } });
send({ t: 'appear', ctx: 'jumpSalvage', settings: { press: 'l:jump_salvage', label: 'Salvage' } });
send({ t: 'appear', ctx: 'jumpFlight', settings: { press: 'l:jump_flight', label: 'Flight' } });
onTick();
assert.equal(lastDrawFor('vp12_5_0').key.label, 'Hull', '12-key page 5 slot 0 mirrors Combat');
assert.equal(lastDrawFor('jumpSalvage').key.label, 'Salvage');
assert.equal(lastDrawFor('jumpSalvage').key.icon, 'wrench');
send({ t: 'down', ctx: 'jumpSalvage' });
onTick();
assert.equal(lastDrawFor('vp12_5_0').key.label, 'Salvage mode', '12-key page 5 snaps to Salvage');
assert.equal(lastDrawFor('vp12_5_11').key.label, 'Gimbal mode', '12-key page 5 slot 11 uses curated 12-key Salvage slot');
send({ t: 'down', ctx: 'jumpFlight' });
onTick();
assert.equal(lastDrawFor('vp12_5_0').key.label, 'Speed', '12-key quick jump to Flight works');
assert.equal(lastDrawFor('vp12_5_11').key.label, 'Boost reserve', '12-key Flight slot 11 uses curated 12-key layout');

// 4. Disappearance & disconnect
send({ t: 'gone', ctx: 'key' });
let before = pressed.length;
send({ t: 'down', ctx: 'key' });
assert.equal(pressed.length, before);
onLink({ type: 'close' });
before = turned.length;
send({ t: 'rotate', ctx: 'dial', ticks: 3 });
assert.equal(turned.length, before);

console.log('PASS: catalog, rendering, theme, press, dial ticks, refusal, dynamic & static icons, telemetry-only preservation, settings modes, disappearance, disconnect');
