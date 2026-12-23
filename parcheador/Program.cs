using System; using System.IO; using System.Linq; using System.Threading.Tasks;
using Avalonia; using Avalonia.Controls; using Avalonia.Controls.ApplicationLifetimes; using Avalonia.Input; using Avalonia.Interactivity; using Avalonia.Markup.Xaml; using Avalonia.Media; using Avalonia.Platform.Storage; using Avalonia.Threading;

namespace VesperiaEs;

public partial class App : Application {
    public override void Initialize() { AvaloniaXamlLoader.Load(this); }
    public override void OnFrameworkInitializationCompleted() { if (ApplicationLifetime is IClassicDesktopStyleApplicationLifetime d) d.MainWindow = new MainWindow(); base.OnFrameworkInitializationCompleted(); }

    [STAThread] static int Main(string[] a) {
        if (a.Length == 3 && (a[0] == "/instalar" || a[0] == "/restaurar")) {      // sin ventana: /instalar <carpeta> <registro.txt>
            using var w = new StreamWriter(a[^1]);
            try { var p = new Parche(w.WriteLine, delegate { }); if (a[0] == "/instalar") p.Instalar(a[1]); else p.Restaurar(a[1]); return 0; } catch (Exception e) { w.WriteLine("ERROR: " + e.Message); return 1; }
        }
        return AppBuilder.Configure<App>().UsePlatformDetect().StartWithClassicDesktopLifetime(a);
    }
}

public partial class MainWindow : Window {
    bool busy;
    public MainWindow() {
        InitializeComponent();
        var v = typeof(App).Assembly.GetName().Version!.ToString(2); Title = "Tales of Vesperia PS3 - Español latino v" + v; VersionText.Text = "Versión " + v;
        DragDrop.SetAllowDrop(Folder, true); Folder.AddHandler(DragDrop.DropEvent, (_, e) => { if (e.DataTransfer.TryGetFiles()?.FirstOrDefault()?.TryGetLocalPath() is { } f) { Folder.Text = f; e.Handled = true; } });
        Closing += (_, e) => { if (busy) { e.Cancel = true; Say("Espera a que termine.", false); } };
    }
    void Say(string s, bool error) { Status.Text = s; Status.Foreground = error ? Brushes.LightSalmon : Brushes.White; }
    void Add(string s) { Dispatcher.UIThread.Post(() => { Log.Text += s + "\n"; Log.CaretIndex = Log.Text.Length; }); }
    async void OnBrowse(object? s, RoutedEventArgs e) { var d = await StorageProvider.OpenFolderPickerAsync(new FolderPickerOpenOptions { Title = "Elige la carpeta que contiene PS3_GAME" }); if (d.FirstOrDefault()?.TryGetLocalPath() is { } p) Folder.Text = p; }
    void OnInstall(object? s, RoutedEventArgs e) { Run(true); }
    void OnRemove(object? s, RoutedEventArgs e) { Run(false); }
    async void Run(bool install) {
        string folder = Folder.Text ?? "";
        if (folder.Trim() == "") { Say("Elige primero la carpeta del juego.", true); return; }
        Log.Text = ""; Bar.Value = 0; Busy(true); Say("Trabajando...", false); string? error = null;
        try { var p = new Parche(Add, v => Dispatcher.UIThread.Post(() => Bar.Value = v)); await Task.Run(() => { if (install) p.Instalar(folder); else p.Restaurar(folder); }); }
        catch (Exception x) { error = x.Message; Add("\nERROR: " + error); }
        Busy(false); Say(error != null ? "No se pudo. Mira el mensaje de arriba." : install ? "El juego está en español." : "El juego está como antes.", error != null);
    }
    void Busy(bool b) { busy = b; Folder.IsEnabled = Browse.IsEnabled = Install.IsEnabled = Remove.IsEnabled = !b; }
}
