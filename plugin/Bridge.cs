using System.Diagnostics;
using System.Net.WebSockets;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Threading.Channels;

namespace Loupedeck.VerseMFDLoupedeckPlugin;

internal sealed class Bridge : IDisposable
{
    private readonly object gate = new();
    private readonly CancellationTokenSource lifetime = new();
    private readonly Dictionary<string, Control> controls = new();
    private readonly string local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
    private ChannelWriter<string> outgoing;
    private bool linked;
    private JsonObject catalog = new();
    private DateTime lastStart;
    private long lastDialInteractionTicks;
    private int activePage = -1;
    private readonly List<(long Ticks, int Page, int Slot)> pageHits = new();
    public Action<string> Log { get; set; }
    public event Action KeysChanged;
    public event Action DialsChanged;
    public event Action CatalogChanged;
    private bool DialRecentlyActive => lastDialInteractionTicks != 0 && Environment.TickCount64 - Volatile.Read(ref lastDialInteractionTicks) <= 2000;
    public bool Connected { get { lock (gate) return linked; } }
    public JsonObject Catalog { get { lock (gate) return (JsonObject)catalog.DeepClone(); } }

    private sealed class Control
    {
        public string Id;
        public bool Dial;
        public JsonObject Settings;
        public string Image;
        public DateTime Accessed;
    }

    public void Start() => _ = Task.Run(RunAsync);

    private Control Register(JsonObject settings, bool dial)
    {
        var id = (dial ? "dial-" : "key-") + Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(settings.ToJsonString())));
        if (!controls.TryGetValue(id, out var control))
        {
            // SDK exposes action settings rather than physical appearance/disappearance events.
            // Keep a bounded cache of configurations requested by the device or editor.
            if (controls.Count >= 512)
            {
                var oldest = controls.Values.MinBy(c => c.Accessed);
                controls.Remove(oldest.Id);
                Send(new { t = "gone", ctx = oldest.Id });
            }
            control = new Control { Id = id, Settings = settings, Dial = dial };
            controls.Add(id, control);
            Appear(control);
        }
        control.Accessed = DateTime.UtcNow;
        return control;
    }

    private static bool TryParseVirtualPage(JsonObject settings, out int page, out int slot)
    {
        page = -1;
        slot = -1;
        var press = settings?["press"]?.ToString();
        if (press == null) return false;
        int offset;
        if (press.StartsWith("l:vpage_", StringComparison.Ordinal)) offset = 8;
        else if (press.StartsWith("l:vpage12_", StringComparison.Ordinal)) offset = 10;
        else return false;
        var rest = press.AsSpan(offset);
        var sep = rest.IndexOf("_slot_".AsSpan(), StringComparison.Ordinal);
        if (sep <= 0) return false;
        return int.TryParse(rest[..sep], out page) && int.TryParse(rest[(sep + 6)..], out slot) && page >= 0 && slot >= 0;
    }

    private void SetActivePageLocked(int page)
    {
        if (page < 0 || page == activePage) return;
        activePage = page;
        Send(new { t = "page", page });
    }

    private void ObserveVirtualPageLocked(JsonObject settings)
    {
        if (!TryParseVirtualPage(settings, out var page, out var slot)) return;
        var now = Environment.TickCount64;
        pageHits.Add((now, page, slot));
        var cutoff = now - 150;
        pageHits.RemoveAll(h => h.Ticks < cutoff);
        var counts = new Dictionary<int, HashSet<int>>();
        foreach (var h in pageHits)
        {
            if (!counts.TryGetValue(h.Page, out var slots)) counts[h.Page] = slots = new HashSet<int>();
            slots.Add(h.Slot);
        }
        int candidate = -1;
        foreach (var kv in counts)
        {
            if (kv.Value.Count >= 4)
            {
                if (candidate >= 0) return; // Multiple pages active (e.g. desktop UI bulk load) — ignore.
                candidate = kv.Key;
            }
            else if (kv.Value.Count >= 2 && candidate >= 0 && kv.Key != candidate)
            {
                return;
            }
        }
        if (candidate >= 0 && !counts.Any(kv => kv.Key != candidate && kv.Value.Count >= 2))
            SetActivePageLocked(candidate);
    }

    public BitmapImage Image(JsonObject settings, bool dial, int width, int height)
    {
        string image;
        bool connected;
        lock (gate)
        {
            var control = Register(settings, dial);
            if (!dial) ObserveVirtualPageLocked(settings);
            image = control.Image;
            connected = linked;
        }
        if (image != null)
        {
            try { return BitmapImage.FromArray(Convert.FromBase64String(image)); }
            catch (Exception ex) { Log?.Invoke($"Could not decode VerseMFD image: {ex.GetType().Name}"); }
        }
        return BitmapImage.FromSvg(connected
            ? "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 144 144'><rect width='144' height='144' rx='10' fill='#13252d'/><text x='72' y='75' fill='#aad9e6' font-size='17' text-anchor='middle'>Loading…</text></svg>"
            : "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 144 144'><rect width='144' height='144' rx='10' fill='#18232a'/><text x='72' y='60' fill='#8cb7c4' font-size='17' text-anchor='middle'>VerseMFD</text><text x='72' y='90' fill='#efb96c' font-size='17' text-anchor='middle'>OFFLINE</text></svg>");
    }

    public bool Act(JsonObject settings, bool dial, int? steps = null)
    {
        if (dial || settings?["press"]?.ToString() == "l:toggle_auto_follow")
            Volatile.Write(ref lastDialInteractionTicks, Environment.TickCount64);
        lock (gate)
        {
            if (!linked)
            {
                if (!steps.HasValue) StartVerseMfd();
                return false;
            }
            var control = Register(settings, dial);
            if (!dial && TryParseVirtualPage(settings, out var page, out _)) SetActivePageLocked(page);
            if (steps.HasValue)
            {
                if (steps.Value != 0) Send(new { t = "rotate", ctx = control.Id, ticks = Math.Sign(steps.Value) });
            }
            else Send(new { t = "down", ctx = control.Id });
            return true;
        }
    }

    private void Appear(Control control) => Send(new { t = "appear", ctx = control.Id, controller = control.Dial ? "Encoder" : "Keypad", settings = control.Settings });
    private void Send(object message)
    {
        if (linked) outgoing?.TryWrite(JsonSerializer.Serialize(message));
    }

    private IEnumerable<string> LinkDirs()
    {
        yield return Path.Combine(local, "VerseMFD", "links");
        var packages = Path.Combine(local, "Packages");
        if (Directory.Exists(packages))
            foreach (var dir in Directory.GetDirectories(packages, "VerseGuide.VerseMFD_*"))
                yield return Path.Combine(dir, "LocalState", "links");
    }

    private IEnumerable<string> LinkFiles()
    {
        foreach (var dir in LinkDirs())
        {
            if (!Directory.Exists(dir)) continue;
            var exact = Path.Combine(dir, "loupedeck.json");
            if (File.Exists(exact)) yield return exact;
            foreach (var file in Directory.GetFiles(dir, "loupedeck-*.json"))
                yield return file;
        }
    }

    private JsonObject FindLink()
    {
        try
        {
            foreach (var path in LinkFiles().Where(File.Exists).OrderByDescending(File.GetLastWriteTimeUtc))
            {
                try
                {
                    var file = JsonNode.Parse(File.ReadAllText(path))?.AsObject();
                    if (file?["port"]?.GetValue<int>() is > 0 and <= 65535 && !string.IsNullOrWhiteSpace(file["token"]?.GetValue<string>())) return file;
                }
                catch (Exception) { /* Link file may be replaced while reading. */ }
            }
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
        return null;
    }

    private async Task RunAsync()
    {
        var token = lifetime.Token;
        while (!token.IsCancellationRequested)
        {
            try
            {
                var link = FindLink();
                if (link != null) await ConnectAsync(link, token);
            }
            catch (OperationCanceledException) when (token.IsCancellationRequested) { break; }
            catch (Exception ex) { Debug.WriteLine($"VerseMFD link: {ex.GetType().Name}"); }
            finally
            {
                bool changed;
                lock (gate)
                {
                    changed = linked;
                    linked = false;
                    outgoing = null;
                    catalog = new();
                    foreach (var control in controls.Values) control.Image = null;
                }
                if (changed) { KeysChanged?.Invoke(); CatalogChanged?.Invoke(); }
            }
            try { await Task.Delay(2000, token); }
            catch (OperationCanceledException) { break; }
        }
    }

    private async Task ConnectAsync(JsonObject link, CancellationToken stop)
    {
        using var socket = new ClientWebSocket();
        using var attempt = CancellationTokenSource.CreateLinkedTokenSource(stop);
        attempt.CancelAfter(TimeSpan.FromSeconds(8));
        await socket.ConnectAsync(new Uri($"ws://127.0.0.1:{link["port"].GetValue<int>()}"), attempt.Token);
        var hello = JsonSerializer.Serialize(new { t = "hello", token = link["token"].GetValue<string>(), app = "Loupedeck", plugin = "1.0.0" });
        await socket.SendAsync(Encoding.UTF8.GetBytes(hello), WebSocketMessageType.Text, true, attempt.Token);
        var first = await ReadAsync(socket, attempt.Token);
        if (first?["t"]?.ToString() != "welcome") return;
        attempt.CancelAfter(Timeout.InfiniteTimeSpan);
        var queue = Channel.CreateBounded<string>(new BoundedChannelOptions(512) { FullMode = BoundedChannelFullMode.Wait, SingleReader = true });
        lock (gate)
        {
            outgoing = queue.Writer;
            linked = true;
            Send(new { t = "lists", ctx = "catalog" });
            foreach (var control in controls.Values) Appear(control);
            if (activePage >= 0) Send(new { t = "page", page = activePage });
        }
        KeysChanged?.Invoke();
        using var connection = CancellationTokenSource.CreateLinkedTokenSource(stop);
        var send = Task.Run(async () =>
        {
            await foreach (var message in queue.Reader.ReadAllAsync(connection.Token))
                await socket.SendAsync(Encoding.UTF8.GetBytes(message), WebSocketMessageType.Text, true, connection.Token);
        }, connection.Token);
        try
        {
            while (socket.State == WebSocketState.Open)
            {
                var read = ReadAsync(socket, connection.Token);
                if (await Task.WhenAny(read, send) == send) { await send; break; }
                var message = await read;
                if (message == null) break;
                Receive(message);
            }
        }
        finally
        {
            queue.Writer.TryComplete();
            connection.Cancel();
            try { await send; } catch (OperationCanceledException) { }
        }
    }

    private static async Task<JsonObject> ReadAsync(ClientWebSocket socket, CancellationToken stop)
    {
        var buffer = new byte[16384];
        using var data = new MemoryStream();
        WebSocketReceiveResult result;
        do
        {
            result = await socket.ReceiveAsync(new ArraySegment<byte>(buffer), stop);
            if (result.MessageType == WebSocketMessageType.Close) return null;
            if (result.MessageType != WebSocketMessageType.Text || data.Length + result.Count > 16 * 1024 * 1024) throw new InvalidDataException("Invalid link message");
            data.Write(buffer, 0, result.Count);
        } while (!result.EndOfMessage);
        return JsonNode.Parse(data.ToArray())?.AsObject();
    }

    private void Receive(JsonObject message)
    {
        switch (message["t"]?.ToString())
        {
            case "lists":
                lock (gate) catalog = message;
                CatalogChanged?.Invoke();
                break;
            case "image":
                var ctx = message["ctx"]?.ToString() ?? "";
                var data = message["img"]?.ToString() ?? "";
                var comma = data.IndexOf(',');
                if (comma >= 0) data = data[(comma + 1)..];
                bool isDial;
                lock (gate)
                {
                    if (!controls.TryGetValue(ctx, out var control) || control.Image == data) return;
                    if (control.Image == null) Log?.Invoke($"Received first rendered {(control.Dial ? "dial" : "key")} image ({data.Length} base64 characters)");
                    control.Image = data;
                    isDial = control.Dial;
                }
                if (isDial)
                {
                    if (DialRecentlyActive) DialsChanged?.Invoke();
                }
                else
                {
                    KeysChanged?.Invoke();
                }
                break;
        }
    }

    private void StartVerseMfd()
    {
        if (DateTime.UtcNow - lastStart < TimeSpan.FromSeconds(10)) return;
        lastStart = DateTime.UtcNow;
        var start = FindLink()?["start"]?.ToString();
        try
        {
            if (start != null && Path.IsPathFullyQualified(start) && Path.GetFileName(start).Equals("VerseMFD.exe", StringComparison.OrdinalIgnoreCase) && File.Exists(start))
                Process.Start(new ProcessStartInfo(start) { UseShellExecute = true });
            else if (start != null && System.Text.RegularExpressions.Regex.IsMatch(start, @"^shell:AppsFolder\\VerseGuide\.VerseMFD_[a-z0-9]+!VerseMFD$", System.Text.RegularExpressions.RegexOptions.IgnoreCase))
                Process.Start(new ProcessStartInfo("explorer.exe", start) { UseShellExecute = true });
        }
        catch (Exception ex) { Debug.WriteLine($"VerseMFD start: {ex.GetType().Name}"); }
    }

    public void Dispose() => lifetime.Cancel();
}


