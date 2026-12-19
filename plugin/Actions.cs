using System.Globalization;
using System.Text.Json.Nodes;

namespace Loupedeck.VerseMFDLoupedeckPlugin;

public sealed class VerseMFDLoupedeckPlugin : Plugin
{
    internal Bridge Link { get; } = new Bridge();
    public override bool HasNoApplication => true;
    public override bool UsesApplicationApiOnly => true;
    public override bool Install() => true;
    public override void Load()
    {
        Link.Log = message => Log.Info(message);
        Link.Start();
    }
    public override void Unload() => Link?.Dispose();
}

internal sealed class Editor : IDisposable
{
    private readonly bool dial;
    private readonly ActionEditor editor;
    private readonly Action repaint;
    private Bridge link;
    private Timer timer;
    private int dirty;
    private readonly string[] slots;
    private readonly string[] lists;

    public Editor(ActionEditor editor, bool dial, Action repaint)
    {
        this.editor = editor;
        this.dial = dial;
        this.repaint = repaint;
        slots = dial ? new[] { "right", "left", "press" } : new[] { "press" };
        lists = slots.Concat(new[] { "show", "as", "icon", "theme" }).ToArray();
        Text("search", "Search actions and values", "gear, quantum, fuel…");
        foreach (var slot in slots)
        {
            List(slot, slot == "press" ? "Press" : $"Turn {slot}");
            Text(slot + "Keys", "Custom keys (if Keyboard keys)", "lalt+up");
        }
        Text("hold", "Hold (ms, optional)", "0–10000");
        Text("label", "Label (optional)", "Automatic");
        List("show", "Show telemetry");
        List("as", "Display format");
        Text("min", "Minimum (optional)", "Auto");
        Text("max", "Maximum (optional)", "Auto");
        List("icon", "Icon");
        Text("svg", "Custom SVG markup (optional)", "<svg …>…</svg>");
        List("theme", "Theme");
        editor.ListboxItemsRequested += Populate;
        editor.ControlValueChanged += (_, e) =>
        {
            if (e.ControlName == "search") foreach (var name in slots.Concat(new[] { "show", "icon" })) editor.ListboxItemsChanged(name);
            var label = e.ActionEditorState.GetControlValue("label");
            if (!string.IsNullOrWhiteSpace(label)) e.ActionEditorState.SetDisplayName(label);
        };
    }

    private void Text(string name, string label, string placeholder) => editor.AddControlEx(new ActionEditorTextbox(name, label).SetPlaceholder(placeholder));
    private void List(string name, string label) => editor.AddControlEx(new ActionEditorListbox(name, label));

    public void Connect(Bridge bridge)
    {
        link = bridge;
        if (dial) link.DialsChanged += Dirty;
        else link.KeysChanged += Dirty;
        link.CatalogChanged += RefreshCatalog;
        timer = new Timer(_ =>
        {
            if (Interlocked.Exchange(ref dirty, 0) != 0) repaint();
        }, null, 100, 100);
    }
    private void Dirty() => Interlocked.Exchange(ref dirty, 1);
    private void RefreshCatalog()
    {
        foreach (var name in lists) editor.ListboxItemsChanged(name);
    }
    public void Dispose()
    {
        timer?.Dispose();
        if (link == null) return;
        if (dial) link.DialsChanged -= Dirty;
        else link.KeysChanged -= Dirty;
        link.CatalogChanged -= RefreshCatalog;
    }

    private void Populate(object sender, ActionEditorListboxItemsRequestedEventArgs e)
    {
        var name = e.ControlName;
        var selected = e.ActionEditorState.GetControlValue(name);
        var catalog = link?.Catalog ?? new JsonObject();
        var search = (e.ActionEditorState.GetControlValue("search") ?? "").Split(' ', StringSplitOptions.RemoveEmptyEntries);
        var added = new HashSet<string>();
        void Add(string id, string label, string group = "")
        {
            if (added.Add(id)) e.AddItem(id, label, group);
        }
        void FromCatalog(string key, bool grouped, bool filter)
        {
            if (catalog[key] is not JsonArray rows) return;
            foreach (var row in rows.OfType<JsonArray>())
            {
                if (row.Count < 2) continue;
                var id = row[0]?.ToString() ?? "";
                var title = row[1]?.ToString() ?? id;
                var group = grouped && row.Count > 2 ? row[2]?.ToString() ?? "" : "";
                if (filter && id != selected && !search.All(word => $"{id} {title} {group}".Contains(word, StringComparison.OrdinalIgnoreCase))) continue;
                Add(id, string.IsNullOrEmpty(group) ? title : $"{group} · {title}");
            }
        }
        if (slots.Contains(name))
        {
            Add("_none", "Nothing");
            Add("k:", "Keyboard keys");
            FromCatalog("actions", true, true);
        }
        else if (name == "show")
        {
            Add("_auto", "Auto (from action)");
            Add("none", "Nothing");
            FromCatalog("values", true, true);
        }
        else if (name == "as")
        {
            Add("_auto", "Auto"); Add("number", "Number"); Add("bar", "Number and bar"); Add("gauge", "Gauge");
        }
        else if (name == "theme")
        {
            Add("_auto", "Module default");
            FromCatalog("themes", false, false);
        }
        else if (name == "icon")
        {
            Add("_auto", "Auto"); Add("none", "No icon"); Add("_svg", "Custom SVG markup");
            if (catalog["icons"] is JsonArray icons)
                foreach (var icon in icons)
                {
                    var id = icon?.ToString() ?? "";
                    if (id == selected || search.All(word => id.Contains(word, StringComparison.OrdinalIgnoreCase))) Add(id, id);
                }
        }
        if (!string.IsNullOrEmpty(selected) && !added.Contains(selected)) Add(selected, selected);
        e.SetSelectedItemName(string.IsNullOrEmpty(selected) ? added.FirstOrDefault() ?? "_auto" : selected);
    }

    public JsonObject Settings(ActionEditorActionParameters parameters)
    {
        var settings = new JsonObject();
        string Get(string name) => parameters.GetString(name, "")?.Trim() ?? "";
        void Set(string name, string value)
        {
            if (!string.IsNullOrEmpty(value) && value != "_none" && value != "_auto") settings[name] = value;
        }
        foreach (var slot in slots)
        {
            var action = Get(slot);
            if (action == "k:")
            {
                var keys = string.Concat(Get(slot + "Keys").Where(c => !char.IsWhiteSpace(c))).ToLowerInvariant();
                if (keys.Length > 0) Set(slot, action + keys);
            }
            else Set(slot, action);
        }
        foreach (var name in new[] { "label", "show", "as", "theme" }) Set(name, Get(name));
        foreach (var name in new[] { "min", "max", "hold" })
            if (double.TryParse(Get(name), NumberStyles.Float, CultureInfo.InvariantCulture, out var number) && double.IsFinite(number))
                settings[name] = name == "hold" ? Math.Clamp(number, 0, 10000) : number;
        var icon = Get("icon");
        if (icon == "_svg")
        {
            var svg = Get("svg");
            if (svg.Length <= 64000 && svg.Contains("<svg", StringComparison.OrdinalIgnoreCase)) settings["svg"] = svg;
        }
        else Set("icon", icon);
        return settings;
    }

    public BitmapImage Image(ActionEditorActionParameters p, int w, int h) => link?.Image(Settings(p), dial, w, h);
    public bool Act(ActionEditorActionParameters p, int? direction = null) => link?.Act(Settings(p), dial, direction) ?? false;
    public string Label(ActionEditorActionParameters p) => p.GetString("label", "");
}

public sealed class VerseMFDKey : ActionEditorCommand
{
    private readonly Editor controls;
    public VerseMFDKey()
    {
        Name = "VerseMFDKey";
        DisplayName = "VerseMFD key";
        GroupName = "VerseMFD";
        Description = "A live telemetry tile, with an optional press action.";
        controls = new Editor(ActionEditor, false, ActionImageChanged);
    }
    protected override bool OnLoad() { controls.Connect(((VerseMFDLoupedeckPlugin)Plugin).Link); return true; }
    protected override bool OnUnload() { controls.Dispose(); return true; }
    protected override bool RunCommand(ActionEditorActionParameters parameters) => controls.Act(parameters);
    protected override BitmapImage GetCommandImage(ActionEditorActionParameters parameters, int width, int height) => controls.Image(parameters, width, height);
    protected override string GetCommandDisplayName(ActionEditorActionParameters parameters) => "";
}

public sealed class VerseMFDDial : ActionEditorAdjustment
{
    private readonly Editor controls;
    public VerseMFDDial() : base(true)
    {
        Name = "VerseMFDDial";
        DisplayName = "VerseMFD dial";
        GroupName = "VerseMFD";
        Description = "Clockwise and counterclockwise actions, optional press and live telemetry.";
        ResetCommandDisplayName = "Press VerseMFD dial";
        controls = new Editor(ActionEditor, true, ActionImageChanged);
    }
    protected override bool OnLoad() { controls.Connect(((VerseMFDLoupedeckPlugin)Plugin).Link); return true; }
    protected override bool OnUnload() { controls.Dispose(); return true; }
    protected override bool RunCommand(ActionEditorActionParameters parameters) => controls.Act(parameters);
    protected override bool ApplyAdjustment(ActionEditorActionParameters parameters, int diff) => controls.Act(parameters, diff);
    protected override BitmapImage GetAdjustmentImage(ActionEditorActionParameters parameters, int width, int height) => controls.Image(parameters, width, height);
    protected override BitmapImage GetCommandImage(ActionEditorActionParameters parameters, int width, int height) => controls.Image(parameters, width, height);
    protected override string GetAdjustmentDisplayName(ActionEditorActionParameters parameters) => "";
    protected override string GetCommandDisplayName(ActionEditorActionParameters parameters) => "";
}


public sealed class VerseMFDLoupedeckApplication : ClientApplication
{
    protected override string GetProcessName() => "";
    protected override string GetBundleName() => "";
    public override ClientApplicationStatus GetApplicationStatus() => ClientApplicationStatus.Unknown;
}

