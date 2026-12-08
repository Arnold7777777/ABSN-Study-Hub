using System;
using System.Diagnostics;
using System.IO;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;

internal static class StudyHubVlc
{
    private static readonly Regex Link = new Regex(
        @"\Aabsn-study-vlc://play/([a-z0-9][a-z0-9_-]{0,140}\.(?:m3u8?|xspf))/?\z",
        RegexOptions.CultureInvariant | RegexOptions.IgnoreCase);
    private const string PublishedPlaylists = "https://arnold7777777.github.io/ABSN-Study-Hub/playlists/";

    // Keep Study Hub audio processing scoped to these launches. An already-running VLC
    // instance can ignore command-line audio settings and carry over its playback speed.
    private const string PlaybackProfile =
        "--no-one-instance --no-one-instance-when-started-from-file --rate=1.0 --audio-time-stretch " +
        "--extraintf=luaintf --lua-intf=studyhub-vlc-tempo " +
        "--audio-filter=param_eq:compressor:normvol:gain " +
        "--param-eq-lowf=125 --param-eq-lowgain=-4 --param-eq-f1=230 --param-eq-gain1=-2 " +
        "--param-eq-f3=2800 --param-eq-gain3=2 --param-eq-q3=1 " +
        "--compressor-threshold=-22 --compressor-ratio=5 --compressor-attack=2 --compressor-rms-peak=1 " +
        "--compressor-release=180 --compressor-knee=5 --compressor-makeup-gain=12 " +
        "--norm-buff-size=12 --norm-max-level=1.7 --gain-value=0.60";

    [STAThread]
    private static int Main(string[] arguments)
    {
        Match match = arguments.Length == 1 ? Link.Match(arguments[0]) : Match.Empty;
        if (!match.Success)
            return 2;

        string library = AppDomain.CurrentDomain.BaseDirectory;
        string file = match.Groups[1].Value;
        string directory = Path.Combine(library, "Playlists");
        string playlist = Path.Combine(directory, file);
        string playback = File.Exists(playlist) ? playlist : PublishedPlaylists + file;
        string vlc = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles),
                                  "VideoLAN", "VLC", "vlc.exe");
        if (!File.Exists(vlc))
        {
            MessageBox.Show("VLC could not be found. Install VLC, or open the downloaded playlist with your VLC installation.",
                            "Study Hub VLC", MessageBoxButtons.OK, MessageBoxIcon.Information);
            return 3;
        }

        try
        {
            using (var startup = new Mutex(false, "Local\\StudyHubVlcPlaylistLaunch"))
            {
                try
                {
                    if (!startup.WaitOne(TimeSpan.FromSeconds(5)))
                        return 5;
                }
                catch (AbandonedMutexException) { /* This launch owns the mutex now. */ }
                try
                {
                    string session = Path.Combine(library, "Playback session.txt");
                    ClosePreviousPlaylist(session, vlc);
                    var launch = new ProcessStartInfo
                    {
                        FileName = vlc,
                        Arguments = PlaybackProfile + " \"" + playback + "\"",
                        WorkingDirectory = Directory.Exists(directory) ? directory : library,
                        UseShellExecute = false
                    };
                    launch.EnvironmentVariables["STUDY_HUB_VLC_RATES"] = Path.Combine(library, "Playback rates.tsv");
                    launch.EnvironmentVariables["STUDY_HUB_VLC_SILENCE"] = Path.Combine(library, "Playback silence.tsv");
                    using (Process player = Process.Start(launch))
                    {
                        File.WriteAllText(session, player.Id + " " + player.StartTime.ToUniversalTime().Ticks);
                    }
                    File.AppendAllText(Path.Combine(library, "Playback launches.log"),
                        DateTimeOffset.Now.ToString("o") + " " + file + Environment.NewLine);
                }
                finally
                {
                    startup.ReleaseMutex();
                }
            }
            return 0;
        }
        catch (Exception error)
        {
            MessageBox.Show(error.Message, "Study Hub VLC", MessageBoxButtons.OK, MessageBoxIcon.Information);
            return 4;
        }
    }

    private static void ClosePreviousPlaylist(string session, string vlc)
    {
        if (!File.Exists(session))
            return;

        string[] parts = File.ReadAllText(session).Split(' ');
        int id;
        long started;
        if (parts.Length != 2 || !int.TryParse(parts[0], out id) || !long.TryParse(parts[1], out started))
            return;

        try
        {
            using (Process previous = Process.GetProcessById(id))
            {
                if (previous.StartTime.ToUniversalTime().Ticks == started &&
                    string.Equals(previous.MainModule.FileName, vlc, StringComparison.OrdinalIgnoreCase))
                    previous.CloseMainWindow();
            }
        }
        catch (ArgumentException) { /* The earlier player already closed. */ }
        catch (InvalidOperationException) { /* The earlier player closed during the check. */ }
        catch (System.ComponentModel.Win32Exception) { /* The earlier process is inaccessible. */ }
    }
}
