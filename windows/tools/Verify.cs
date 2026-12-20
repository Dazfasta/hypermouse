using System;
using System.IO;
using System.Linq;
using System.Globalization;
using System.Threading;
using System.Windows.Forms;
using System.Collections.Generic;

class Verify {
    static void Check(bool ok, string label) { if (!ok) throw new Exception(label); }
    static IEnumerable<Control> Children(Control c) {
        foreach (Control child in c.Controls) {
            yield return child;
            foreach (var nested in Children(child)) yield return nested;
        }
    }
    [STAThread] static void Main() {
        Check(Path.GetFullPath(Model.Dir) == Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "config"), "isolated config");
        Thread.CurrentThread.CurrentUICulture = new CultureInfo("it-IT");
        Tr.Set("system"); Check(Tr.T("Settings") == "Impostazioni", "system Italian");
        foreach (var key in Strings.Keys) {
            string value = Strings.Langs["it"][Array.IndexOf(Strings.Keys, key)];
            Check(!String.IsNullOrWhiteSpace(value) && key.Split(new[]{"{}"}, StringSplitOptions.None).Length == value.Split(new[]{"{}"}, StringSplitOptions.None).Length, key);
        }
        foreach (var entry in Strings.Win) Check(entry.Value.ContainsKey("it") && !String.IsNullOrWhiteSpace(entry.Value["it"]),entry.Key);
        Check(Tr.T("unknown string") == "unknown string", "fallback");
        Thread.CurrentThread.CurrentUICulture = new CultureInfo("ja-JP"); Tr.Set("system");
        Check(Tr.Lang == "en", "unsupported system language");
        Directory.CreateDirectory(Model.Dir);
        File.WriteAllText(Model.Store, "{\"profiles\":[{\"name\":\"Demo\",\"apps\":[\"game.exe\"],\"binds\":{\"BTN_SIDE\":\"KEY_A\",\"KEY_1\":\"KEY_A\"}}],\"settings\":{\"advanced\":true}}");
        Model.Load(); string profiles = Json.Write(Model.Profiles);
        Application.EnableVisualStyles(); Th.Apply();
        using (var form = new MainForm()) {
            form.Height = form.MinimumSize.Height; form.Show(); Application.DoEvents();
            // Wheel notifications must not pull the viewport back to a highlighted binding.
            var viewport = Children(form).OfType<Panel>().Single(c => c.AutoScroll && c.Controls.OfType<FlowLayoutPanel>().Any());
            viewport.AutoScrollPosition = new System.Drawing.Point(0, viewport.DisplayRectangle.Height);
            int bottom = -viewport.AutoScrollPosition.Y;
            Check(bottom > 0, "scroll fixture " + viewport.DisplayRectangle + " / " + viewport.ClientSize);
            foreach (string source in new[]{"XDownScroll","XUpScroll","XLeftScroll","XRightScroll"}) {
                Engine.ButtonSeen(source);
                Application.DoEvents();
                Check(-viewport.AutoScrollPosition.Y == bottom, "wheel moved viewport: " + source);
            }
            foreach (int width in new[]{780, 1100}) {
                form.Width = width;
                foreach (var tab in new[]{"Programs","Buttons","Settings"}) {
                    Children(form).OfType<Button>().First(b => b.Text.EndsWith(tab)).PerformClick();
                    Application.DoEvents();
                }
            }
            var language = Children(form).OfType<ComboBox>().Single(c=>c.Items.Contains("Italiano"));
            language.SelectedItem = "Italiano"; Application.DoEvents();
            Check(Children(form).OfType<Button>().Any(b=>b.Text.EndsWith("Impostazioni")), "live switch");
            foreach (int width in new[]{780, 1100})
            foreach (var tab in new[]{"Programmi","Pulsanti","Impostazioni"}) {
                form.Width = width;
                Children(form).OfType<Button>().First(b=>b.Text.EndsWith(tab)).PerformClick();
                Application.DoEvents();
            }
            foreach (var row in Children(form).OfType<Row>()) {
                var labels = row.Controls.OfType<Label>().OrderBy(l=>l.Top).ToArray();
                Check(labels.All(l=>l.Bottom <= row.ClientSize.Height), "row height");
                if(labels.Length == 2) Check(labels[0].Bottom <= labels[1].Top, "label overlap");
            }
            Model.Load(); Check(Model.SetS("language") == "it" && Tr.Lang == "it", "persistence");
            Check(Json.Write(Model.Profiles) == profiles && Model.ProfileFor("game.exe") != null,"profile compatibility");
            using(var bind = new BindDialog("Prova",null,true)) {
                bind.Show(); var kind = Children(bind).OfType<ComboBox>().First(c=>c.Items.Contains("Azione comune"));
                for(int i=0;i<kind.Items.Count;i++) { kind.SelectedIndex=i; Application.DoEvents(); }
            }
            foreach(Form dialog in new Form[]{new FeedbackForm(),new AddProgramForm(),new KeyCaptureForm("Prova",true)})
                using(dialog) { dialog.Show(); Application.DoEvents(); }
        }
        Console.WriteLine("OK: catalogs, system language, live switch, persistence, fallback, profile match, WinForms pages and dialogs");
    }
}
