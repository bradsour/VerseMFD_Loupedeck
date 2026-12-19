// Loupedeck: VerseMFD keys and dials on a Loupedeck.
//
// An example of a module for a device with keys and screens of its own. It
// uses three parts of the module API:
//   - link:  VerseMFD's plugin for Loupedeck (the companion plugin,
//            run by Loupedeck) connects to this module on this PC. It says
//            which VerseMFD keys and dials show where, with their settings, and
//            passes their presses and turns.
//   - draw:  VerseMFD draws each key (144 × 144) and each dial's part of the
//            display (144 × 144): the game's values now, in a theme.
//   - tap, turn: a press runs what's on the key (a game action, keys, a
//            module's command) as a tap on the MFD would; a turn runs the
//            dial's turn. Refused (keys while the game isn't in front, a
//            layout pack not allowed yet): the key flickers red.
// Each key's settings come from Loupedeck (its settings page there): press,
// show, label, icon, as, min, max, hold, theme; a dial's right, left. A key is
// always made from them (never a layout of the library).
"use strict";

/** The Loupedeck companion plugin version expected by this module (installed separately via Logi Marketplace or GitHub Releases). */
var PLUGIN_VERSION = "1.0.0";
/** A key's picture; a dial's part of the touch screen. */
var KEY = [144, 144];
var DIAL = [144, 144];
/** A press's light; a refusal's red flicker (on, off, on, …); minimum spacing between dial actions (Star Citizen RPC ~310 ms). */
var FLASH_MS = 220;
var DENIED_MS = 660;
var FLICKER_MS = 110;
var DIAL_MIN_MS = 320;

var linked = false; // the plugin is connected

var kitSeen = null; // vmfd.kitVersion() when the lists were last looked at
var plugin = ""; // its version
var decks = []; // [{id, name, columns, rows, type}]
var keys = Object.create(null); // its id in Loupedeck → {ctx, device, col, row, dial, settings, print, flash, denied}
var liveState = Object.create(null); // subscribed telemetry path → latest raw value
var actionShows = Object.create(null); // action id → auto-linked telemetry path from kit
var AUTO_ORDER = []; // circular list of logical state/page ids (0..15)
var AUTO_PAGES = Object.create(null); // logical page id → { title, slots: [{ label, press?, show?, as? }] }
var autoFollow = vmfd.store.get("autoFollow") !== false; // toggled from Loupedeck bottom dial push
var currentPhysicalPage = 0; // physical Loupedeck page index currently displayed (0..15)
var pageOffset = 0; // circular offset so logicalPage(p) = AUTO_ORDER[(p + pageOffset) % N]
var lastDetectedState = "flight";

var AUTO_DETECT_PATHS = [
  "game.state",
  "actor.state.locomotion",
  "actor.state.operator_mode",
  "vehicle.state.type",
  "vehicle.state.flight.state.is_landed",
  "vehicle.state.quantum_travel.state",
  "vehicle.state.power.powerplants",
  "vmfd.can.flight",
  "vmfd.can.turret"
];

/** Bundled MDI/FontAwesome SVGs, telemetry-state icon rules, and default static action icons. */
var BUNDLE = { svgs: Object.create(null), states: Object.create(null), actions: Object.create(null) };
if (typeof vmfd.readFile === "function") {
  try {
    var rawBundle = vmfd.readFile("icons-bundle.json");
    if (rawBundle) {
      var parsedBundle = JSON.parse(rawBundle);
      if (parsedBundle && typeof parsedBundle === "object") {
        BUNDLE.svgs = parsedBundle.svgs || Object.create(null);
        BUNDLE.states = parsedBundle.states || Object.create(null);
        BUNDLE.actions = parsedBundle.actions || Object.create(null);
      }
    }
  } catch (err) {
    vmfd.log("Loupedeck: could not load icons-bundle.json: " + err, "warn");
  }
  try {
    var rawAuto = vmfd.readFile("auto-pages.json");
    if (rawAuto) {
      var parsedAuto = JSON.parse(rawAuto);
      if (parsedAuto && typeof parsedAuto === "object") {
        if (Array.isArray(parsedAuto.order) && parsedAuto.pages) {
          AUTO_ORDER = parsedAuto.order;
          AUTO_PAGES = parsedAuto.pages;
        } else {
          AUTO_PAGES = parsedAuto;
          AUTO_ORDER = Object.keys(parsedAuto);
        }
      }
    }
  } catch (err) {
    vmfd.log("Loupedeck: could not load auto-pages.json: " + err, "warn");
  }
}

function detectPlayerState() {
  var gs = liveState["game.state"];
  var loc = liveState["actor.state.locomotion"];
  if (gs === "FRONT_END" || gs === "LOADING") return "menu";
  if (loc === "ON_FOOT") return "on_foot";
  if (loc === "EVA") return "eva";
  if (loc === "SEATED") {
    var vtype = liveState["vehicle.state.type"];
    if (vtype === "GROUND" || vtype === "GRAVLEV" || vtype === "BOAT") return "ground_vehicle";
    var op = liveState["actor.state.operator_mode"];
    var qt = liveState["vehicle.state.quantum_travel.state"];
    var canFlight = liveState["vmfd.can.flight"];
    var canTurret = liveState["vmfd.can.turret"];
    if (op === "TURRET" || (canTurret === true && canFlight === false)) return "turret";
    if (op === "QUANTUM_NAVIGATION" || qt === "ALIGNING" || qt === "TRAVELING" || qt === "COOLDOWN") return "quantum";
    if (op === "MINING") return "mining";
    if (op === "SALVAGE") return "salvage";
    if (op === "SCANNING") return "scanning";
    if (op === "REFUEL") return "refuel";
    if (op === "COMBAT" || op === "MISSILE") return "combat";
    if (canFlight === false && canTurret !== true) return "crew";
    if (liveState["vehicle.state.flight.state.is_landed"] === true || op === "INACTIVE" || liveState["vehicle.state.power.powerplants"] === false) return "preflight";
    return "flight";
  }
  if (gs && gs !== "IN_GAME" && gs !== "UNSPECIFIED") return "menu";
  return null;
}

function autoStateTitle(id) {
  return (AUTO_PAGES[id] && AUTO_PAGES[id].title) || id;
}

function logicalPageIdFor(physicalPage) {
  var n = AUTO_ORDER.length;
  if (!n) return "flight";
  var idx = ((physicalPage + pageOffset) % n + n) % n;
  return AUTO_ORDER[idx];
}

function currentLogicalPageId() {
  return logicalPageIdFor(currentPhysicalPage);
}

function alignCurrentPageTo(stateId) {
  var n = AUTO_ORDER.length;
  if (!n) return false;
  var target = AUTO_ORDER.indexOf(stateId);
  if (target < 0) return false;
  var nextOffset = ((target - currentPhysicalPage) % n + n) % n;
  if (nextOffset === pageOffset) return false;
  pageOffset = nextOffset;
  return true;
}

function virtualPageOf(s) {
  if (!s || typeof s.press !== "string" || s.press.indexOf("l:vpage") !== 0) return -1;
  var m = /^l:vpage(?:12)?_(\d+)_slot_(\d+)$/.exec(s.press);
  return m ? parseInt(m[1], 10) : -1;
}

function isNearActivePage(p) {
  var n = AUTO_ORDER.length || 16;
  var dist = ((p - currentPhysicalPage) % n + n) % n;
  return dist === 0 || dist === 1 || dist === n - 1;
}

function invalidateVirtualNeighbors() {
  for (var c in keys) {
    var k = keys[c];
    var p = virtualPageOf(k.settings);
    if (p < 0 || isNearActivePage(p)) k.print = null;
  }
}

function syncAutoState() {
  var next = detectPlayerState();
  if (next && Object.prototype.hasOwnProperty.call(AUTO_PAGES, next)) {
    lastDetectedState = next;
  }
  if (!autoFollow || !next) return false;
  if (alignCurrentPageTo(next)) {
    status();
    return true;
  }
  return false;
}

var QUICK_JUMP_ICONS = {
  auto: { label: "Auto", icon: "radar" },
  flight: { label: "Flight", icon: "plane" },
  preflight: { label: "Pre-flight", icon: "circle-power" },
  quantum: { label: "Navigation", icon: "orbit" },
  combat: { label: "Combat", icon: "crosshair" },
  mining: { label: "Mining", icon: "pickaxe" },
  salvage: { label: "Salvage", icon: "wrench" },
  on_foot: { label: "Personal", icon: "user" }
};

function expandLocalSettings(s) {
  if (!s || typeof s.press !== "string" || s.press.indexOf("l:") !== 0) return s;
  if (s.press === "l:toggle_auto_follow") {
    var title = autoStateTitle(currentLogicalPageId());
    var toggleCopy = Object.assign({}, s);
    delete toggleCopy.press;
    toggleCopy.show = "none";
    toggleCopy.label = (autoFollow ? "AUTO: " : "MANUAL: ") + title;
    toggleCopy.icon = autoFollow ? "radar" : "lock";
    return toggleCopy;
  }
  if (s.press.indexOf("l:jump_") === 0) {
    var jTarget = s.press.slice(7);
    var meta = QUICK_JUMP_ICONS[jTarget] || { label: autoStateTitle(jTarget), icon: "compass" };
    var jumpCopy = Object.assign({}, s);
    delete jumpCopy.press;
    jumpCopy.show = "none";
    jumpCopy.label = meta.label;
    jumpCopy.icon = meta.icon;
    return jumpCopy;
  }
  var vm = /^l:vpage(12)?_(\d+)_slot_(\d+)$/.exec(s.press);
  if (vm) {
    var pageId = logicalPageIdFor(parseInt(vm[2], 10));
    var vpage = AUTO_PAGES[pageId] || AUTO_PAGES.flight;
    var slotList = vm[1] === "12" && vpage && vpage.slots12 ? vpage.slots12 : (vpage && vpage.slots);
    var vslot = slotList && slotList[parseInt(vm[3], 10)];
    if (vslot) {
      var expanded = Object.assign({}, vslot);
      if (s.theme) expanded.theme = s.theme;
      if (s.design) expanded.design = s.design;
      return expanded;
    }
  }
  var m = /^l:auto_slot_(\d+)$/.exec(s.press);
  if (m) {
    var page = AUTO_PAGES[currentLogicalPageId()] || AUTO_PAGES.flight;
    var slot = page && page.slots && page.slots[parseInt(m[1], 10)];
    if (slot) {
      var autoExpanded = Object.assign({}, slot);
      if (s.theme) autoExpanded.theme = s.theme;
      if (s.design) autoExpanded.design = s.design;
      return autoExpanded;
    }
  }
  return s;
}

function refreshActionShows(kit) {
  var map = Object.create(null);
  ((kit && kit.actions) || []).forEach(function (a) {
    if (a && a.id && a.shows) map[a.id] = a.shows;
  });
  actionShows = map;
}

function primaryAction(s) {
  if (!s) return "";
  var p = s.press || "";
  if (p && p !== "_none") return p;
  var r = s.right || "";
  if (r && r !== "_none") return r;
  var l = s.left || "";
  if (l && l !== "_none") return l;
  return "";
}

function resolveStateIcon(paths, dynamic) {
  var list = Array.isArray(paths) ? paths : [paths];
  var fallback = null;
  if (dynamic) {
    for (var i = 0; i < list.length; i++) {
      var p = list[i];
      var table = BUNDLE.states[p];
      if (!table) continue;
      var val = liveState[p];
      if (val === undefined || val === null || val === "") continue;
      var key = String(val);
      if (key === "UNSPECIFIED") continue;
      if (Object.prototype.hasOwnProperty.call(table, key)) {
        if (i < list.length - 1 && (key === "IDLE" || key === "OFF")) {
          fallback = table[key];
          continue;
        }
        return table[key];
      }
    }
    if (fallback) return fallback;
  }
  for (var j = 0; j < list.length; j++) {
    var t = BUNDLE.states[list[j]];
    if (t && t._default) return t._default;
  }
  return null;
}

function resolveIconId(s) {
  if (!s || s.svg) return null;
  var explicit = s.icon || "";
  if (explicit === "none") return null;
  if (explicit && explicit !== "_auto") {
    return Object.prototype.hasOwnProperty.call(BUNDLE.svgs, explicit) ? explicit : null;
  }
  var mode = (vmfd.settings && vmfd.settings.dynamicIcons) || "on";
  if (mode === "off") return null;
  var act = primaryAction(s);
  if (!act) return null; // Telemetry-only tile: keep uncluttered for live data.
  var dynamic = mode === "on";
  var rule = Object.prototype.hasOwnProperty.call(BUNDLE.actions, act) ? BUNDLE.actions[act] : null;
  if (typeof rule === "string") return rule;
  if (rule && rule.state) return resolveStateIcon(rule.state, dynamic);
  var showPath = (s.show && s.show !== "none" && s.show !== "_auto") ? s.show : (actionShows[act] || "");
  if (showPath && Object.prototype.hasOwnProperty.call(BUNDLE.states, showPath)) {
    return resolveStateIcon(showPath, dynamic);
  }
  return null;
}

function resolvedKey(s) {
  var id = resolveIconId(s);
  if (!id) return s;
  var copy = Object.assign({}, s);
  if (Object.prototype.hasOwnProperty.call(BUNDLE.svgs, id)) {
    delete copy.icon;
    copy.svg = BUNDLE.svgs[id];
  } else {
    delete copy.svg;
    copy.icon = id;
  }
  return copy;
}

function invalidateAll() {
  for (var c in keys) keys[c].print = null;
}

/** Built-in themes renamed (2026-12-08): a key's theme from before still finds its theme. */
var RENAMED = { flagship: "default", anvil: "cockpit", hologram: "holo", "steam-gauge": "steam", neumorphism: "neumorph", frosted: "frost" };
function themeId(v) {
  var p = String(v || "default").split(":");
  p[0] = RENAMED[p[0]] || p[0];
  return p.join(":");
}

/** What VerseMFD draws for a key: its settings, its size, its theme (its own, else the module's for all keys). */
function spec(k) {
  var size = k.dial ? DIAL : KEY;
  var base = expandLocalSettings(k.settings);
  return { key: resolvedKey(base), dial: k.dial, w: size[0], h: size[1], tag: k.ctx, theme: themeId(("theme" in k.settings ? k.settings.theme : k.settings.design) || vmfd.settings.theme) }; // "design" before 2026-12-09
}

/** The themes to pick from: [value, name]; one that comes light and dark twice ("frost:light", "Frost (light)"). */
function themeList(kit) {
  var out = [];
  kit.themes.forEach(function (d) {
    if (d.modes.length < 2) return out.push([d.id, d.name]);
    d.modes.forEach(function (m) { out.push([d.id + ":" + m, d.name + " (" + m + ")"]); });
  });
  return out;
}

/** The module's "Theme for all keys": the themes VerseMFD has now (again when they change). */
var themesSeen = "";
function themeChoices() {
  var list = themeList(vmfd.kit());
  var seen = JSON.stringify(list);
  if (seen === themesSeen) return;
  themesSeen = seen;
  vmfd.setChoices("theme", list);
}

/** The module's theme's name, for a key's settings page. */
function themeName(list) {
  var id = themeId(vmfd.settings.theme);
  var d = list.filter(function (x) { return x[0] === id; })[0];
  return d ? d[1] : "";
}

function older(a, b) {
  var x = String(a).split("."), y = String(b).split(".");
  for (var i = 0; i < Math.max(x.length, y.length); i++) {
    var d = (parseInt(x[i], 10) || 0) - (parseInt(y[i], 10) || 0);
    if (d) return d < 0;
  }
  return false;
}

/**
 * Warn once per plugin version when the installed Loupedeck companion is older than this module.
 */
function remind() {
  if (typeof vmfd.notice !== "function") return;
  if (!older(plugin, PLUGIN_VERSION)) return vmfd.notice("");
  if (vmfd.store.get("reminded") === PLUGIN_VERSION) return;
  vmfd.store.set("reminded", PLUGIN_VERSION);
  vmfd.notice("Loupedeck runs " + (plugin ? "VerseMFD's plugin " + plugin : "an older VerseMFD plugin") + ". This module expects " + PLUGIN_VERSION + ". Update the VerseMFD plugin from the Logi Marketplace (or github.com/bradsour/VerseMFD_Loupedeck/releases).", {
    title: "Update the VerseMFD Loupedeck plugin",

  });
}

/** The module's status line (its card and window in VerseMFD). */
function status() {
  if (!linked) {
    vmfd.status("Waiting for Loupedeck (install the VerseMFD plugin from the Logi Marketplace)");
    return;
  }
  var n = 0, d = 0;
  for (var c in keys) keys[c].dial ? d++ : n++;
  var what = [];
  if (n) what.push(n + (n === 1 ? " key" : " keys"));
  if (d) what.push(d + (d === 1 ? " dial" : " dials"));
  var names = decks.map(function (x) { return x.name; }).filter(Boolean);
  var modeText = AUTO_ORDER.length ? " · " + (autoFollow ? "Auto: " : "Manual: ") + autoStateTitle(currentLogicalPageId()) : "";
  var text = "Connected" + (what.length ? " · " + what.join(", ") : " · no VerseMFD keys yet") + (names.length ? " on " + names.join(", ") : "") + modeText;
  if (older(plugin, PLUGIN_VERSION)) text += " · plugin " + plugin + " is out of date. Update it from the Logi Marketplace.";
  vmfd.status(text);
}

/** A dial: what its turns, press and touch do, for Loupedeck to show with it. */
function describe(k) {
  if (!k.dial) return;
  var d = vmfd.describe(spec(k));
  if (d) vmfd.link.send({ t: "describe", ctx: k.ctx, rotate: d.rotate, push: d.press, touch: d.press });
}

/** For a key's settings page in Loupedeck: what it can do and show (the lists the page has). */
function lists(ctx) {

  var k = keys[ctx], kit = vmfd.kit();
  refreshActionShows(kit);
  var dial = !!(k && k.dial);
  var themes = themeList(kit);
  var extraIcons = Object.keys(BUNDLE.svgs);
  var icons = (kit.icons || []).concat(extraIcons.filter(function (id) { return (kit.icons || []).indexOf(id) < 0; }));
  var localActions = [
    ["l:toggle_auto_follow", "Toggle Auto Follow / Manual", "Loupedeck", "", "Auto follow"],
    ["l:jump_auto", "Jump to Auto Follow page", "Loupedeck", "", "Auto"],
    ["l:jump_flight", "Jump to Flight page", "Loupedeck", "", "Flight"],
    ["l:jump_preflight", "Jump to Pre-flight page", "Loupedeck", "", "Pre-flight"],
    ["l:jump_quantum", "Jump to Navigation page", "Loupedeck", "", "Navigation"],
    ["l:jump_combat", "Jump to Combat page", "Loupedeck", "", "Combat"],
    ["l:jump_mining", "Jump to Mining page", "Loupedeck", "", "Mining"],
    ["l:jump_salvage", "Jump to Salvage page", "Loupedeck", "", "Salvage"],
    ["l:jump_on_foot", "Jump to Personal page", "Loupedeck", "", "Personal"]
  ];
  vmfd.link.send({
    t: "lists",
    ctx: ctx,
    actions: localActions.concat(kit.actions.map(function (a) { return [a.id, a.name, a.group, a.shows, a.caption]; })),
    values: kit.values.map(function (v) { return [v.path, v.name, v.group, v.type, v.ranged, v.caption]; }),
    icons: icons,
    themes: themes,
    settings: k ? k.settings : {},
    dial: dial,
    theme: themeName(themes)
  });
}

function press(k) {
  if (k.settings && k.settings.press === "l:toggle_auto_follow") {
    autoFollow = !autoFollow;
    vmfd.store.set("autoFollow", autoFollow);
    if (autoFollow) {
      var next = detectPlayerState() || lastDetectedState;
      if (next) alignCurrentPageTo(next);
    }
    k.flash = { until: Date.now() + FLASH_MS, at: { x: 0, y: 0, w: 144, h: 144 } };
    invalidateAll();
    status();
    return;
  }
  if (k.settings && typeof k.settings.press === "string" && k.settings.press.indexOf("l:jump_") === 0) {
    var jTarget = k.settings.press.slice(7);
    if (jTarget === "auto") {
      autoFollow = true;
      vmfd.store.set("autoFollow", true);
      alignCurrentPageTo(detectPlayerState() || lastDetectedState);
    } else if (Object.prototype.hasOwnProperty.call(AUTO_PAGES, jTarget)) {
      alignCurrentPageTo(jTarget);
    }
    k.flash = { until: Date.now() + FLASH_MS, at: { x: 0, y: 0, w: 144, h: 144 } };
    invalidateAll();
    status();
    return;
  }
  var r = vmfd.tap(spec(k));
  if (r.unset) return vmfd.link.send({ t: "setup", ctx: k.ctx }); // "Set it up": configure the action in Loupedeck
  if (!r.ran) return;
  if (r.refused) k.denied = Date.now();
  else k.flash = { until: Date.now() + FLASH_MS, at: r.at };
}

function fireTurn(k, dir, now) {
  var s = spec(k);
  s.right = dir > 0;
  s.steps = 1;
  k.lastTurn = now;
  k.pendingTurn = 0;
  var r = vmfd.turn(s);
  if (r.refused) k.denied = now;
}

function turn(k, ticks) {
  if (!ticks) return;
  var dir = ticks > 0 ? 1 : -1;
  var now = Date.now();
  if (!k.lastTurn || now - k.lastTurn >= DIAL_MIN_MS) {
    fireTurn(k, dir, now);
  } else {
    k.pendingTurn = dir;
  }
}

vmfd.onLink(function (e) {
  if (e.type === "open") {
    linked = true;
    plugin = (e.hello && e.hello.plugin) || "";
    keys = Object.create(null);
    decks = [];
    remind();
    lists("catalog");
    return status();
  }
  if (e.type === "close") {
    linked = false;
    keys = Object.create(null);
    decks = [];
    return status();
  }
  var m = e.data || {};
  var k = keys[m.ctx];
  switch (m.t) {
    case "devices":
      decks = m.list || [];
      break;
    case "appear":
      k = keys[m.ctx] = { ctx: m.ctx, device: m.device, col: m.col, row: m.row, dial: m.controller === "Encoder", settings: m.settings || {}, print: null, flash: null, denied: 0, lastTurn: 0, pendingTurn: 0 };
      describe(k);
      break;
    case "gone":
      delete keys[m.ctx];
      break;
    case "settings":
      if (!k) return;
      k.settings = m.settings || {};
      k.print = null;
      describe(k);
      break;
    case "down":
      if (k) press(k);
      return;
    case "rotate":
      if (k) turn(k, m.ticks || 0);
      return;
    case "page":
      if (typeof m.page === "number" && m.page >= 0 && m.page !== currentPhysicalPage) {
        currentPhysicalPage = m.page;
        invalidateVirtualNeighbors();
        status();
      }
      return;
    case "lists":
      return lists(m.ctx);
    default:
      return;
  }
  status();
});

// refused later (the game's answer): that key flickers red
vmfd.onRefused(function (r) {
  var k = keys[r.tag];
  if (k) k.denied = Date.now();
  vmfd.log("Loupedeck: " + r.why);
});

// ten times a second: each key drawn again when something on it changed
var ticks = 0;
vmfd.onTick(function () {
  if (++ticks % 50 === 0) themeChoices(); // a theme added or taken away
  if (!linked) return;
  // what keys can do and show changed (a module approved, a layout added): the settings page open gets it
  if (ticks % 10 === 0) {
    var v = vmfd.kitVersion();
    if (v !== kitSeen) {
      lists("catalog");
      kitSeen = v;
    }
  }
  var now = Date.now();
  for (var c in keys) {
    var k = keys[c];
    if (k.pendingTurn && now - k.lastTurn >= DIAL_MIN_MS) {
      fireTurn(k, k.pendingTurn, now);
    }
    var vp = virtualPageOf(k.settings);
    if (vp >= 0 && !isNearActivePage(vp)) continue;
    var s = spec(k), since = now - k.denied;
    if (since < DENIED_MS) {
      if (Math.floor(since / FLICKER_MS) % 2 === 0) s.light = { role: "danger" };
    } else if (k.flash && k.flash.until > now) {
      s.light = { x: k.flash.at.x, y: k.flash.at.y, w: k.flash.at.w, h: k.flash.at.h, role: "lit" };
    }
    s.since = k.print;
    var r = vmfd.draw(s);
    if (!r) continue;
    if (r.img) vmfd.link.send({ t: "image", ctx: c, img: r.img });
    k.print = r.print;
  }
});

var statePaths = Object.keys(BUNDLE.states).concat(AUTO_DETECT_PATHS.filter(function (p) { return !Object.prototype.hasOwnProperty.call(BUNDLE.states, p); }));
if (statePaths.length && typeof vmfd.subscribe === "function") {
  vmfd.subscribe(statePaths, 5);
}
if (typeof vmfd.onState === "function") {
  vmfd.onState(function (changes) {
    if (!changes || typeof changes !== "object") return;
    var changed = false;
    for (var p in changes) {
      if (liveState[p] !== changes[p]) {
        liveState[p] = changes[p];
        changed = true;
      }
    }
    if (changed) {
      syncAutoState();
      invalidateAll();
    }
  });
}
if (typeof vmfd.onSettings === "function") {
  vmfd.onSettings(invalidateAll);
}

refreshActionShows(vmfd.kit());
themeChoices();
status();



