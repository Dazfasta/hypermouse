/* Hypermouse's tray helper, in C so it stays tiny. It never polls: the desktop tells it when you change program,
 * systemd tells it when the mouse service starts or stops, and the settings file is watched. It shows the tray
 * icon (StatusNotifierItem + dbusmenu over D-Bus) and works out which profile is active. Everything else is done
 * by hm_tray_do.py, which starts, does its job and is gone again.
 *
 *   hypermouse-helper /path/to/src
 * Where this can't be built or run, hm-tray.py does the same job. */
#include <gio/gio.h>
#include <gio/gunixsocketaddress.h>
#include <glib-unix.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define APP "io.github.dazfasta.Hypermouse"
#define UNIT "/org/freedesktop/systemd1/unit/hypermouse_2eservice"
#define KWIN_SCRIPT "hypermouse-focus"
enum { L_NONE, L_OFF, L_ACTIVE, L_ON, L_NOTIFY, L_OPEN, L_QUIT, N_LABELS };
#define N_ITEMS 8       /* 1 profile, 2 ---, 3 bindings on, 4 notices, 5 ---, 6 open, 7 quit */

typedef struct { gboolean everywhere; char *name; GPtrArray *classes, *patterns; } Profile;

static GMainLoop *loop;
static GDBusConnection *bus;
static char *src, *store, *name, *desk;
static char *labels[N_LABELS];
static GPtrArray *profiles;
static gboolean visible = TRUE, notices = TRUE, lights = FALSE;      /* lights: colours or DPI may need work */
static gboolean on = FALSE, dirty = FALSE, busy = FALSE, quitting = FALSE, source_on = FALSE;
static char *win;                                                    /* window class in front, or NULL */
static char *done_name; static gboolean done_on = FALSE;             /* what hm_tray_do.py was last told */
static guint rev = 1, settle_id, store_id, ask_id;

static const char XML[] =
"<node><interface name='org.kde.StatusNotifierItem'>"
"<property name='Category' type='s' access='read'/><property name='Id' type='s' access='read'/>"
"<property name='Title' type='s' access='read'/><property name='Status' type='s' access='read'/>"
"<property name='IconName' type='s' access='read'/><property name='ToolTip' type='(sa(iiay)ss)' access='read'/>"
"<property name='ItemIsMenu' type='b' access='read'/><property name='Menu' type='o' access='read'/>"
"<method name='Activate'><arg type='i' direction='in'/><arg type='i' direction='in'/></method>"
"<method name='SecondaryActivate'><arg type='i' direction='in'/><arg type='i' direction='in'/></method>"
"<method name='ContextMenu'><arg type='i' direction='in'/><arg type='i' direction='in'/></method>"
"<method name='Scroll'><arg type='i' direction='in'/><arg type='s' direction='in'/></method>"
"<signal name='NewIcon'/><signal name='NewStatus'><arg type='s'/></signal><signal name='NewToolTip'/>"
"</interface><interface name='com.canonical.dbusmenu'>"
"<property name='Version' type='u' access='read'/><property name='Status' type='s' access='read'/>"
"<property name='TextDirection' type='s' access='read'/><property name='IconThemePath' type='as' access='read'/>"
"<method name='GetLayout'><arg type='i' direction='in'/><arg type='i' direction='in'/><arg type='as' direction='in'/>"
"<arg type='u' direction='out'/><arg type='(ia{sv}av)' direction='out'/></method>"
"<method name='GetGroupProperties'><arg type='ai' direction='in'/><arg type='as' direction='in'/>"
"<arg type='a(ia{sv})' direction='out'/></method>"
"<method name='GetProperty'><arg type='i' direction='in'/><arg type='s' direction='in'/><arg type='v' direction='out'/></method>"
"<method name='Event'><arg type='i' direction='in'/><arg type='s' direction='in'/><arg type='v' direction='in'/>"
"<arg type='u' direction='in'/></method>"
"<method name='EventGroup'><arg type='a(isvu)' direction='in'/><arg type='ai' direction='out'/></method>"
"<method name='AboutToShow'><arg type='i' direction='in'/><arg type='b' direction='out'/></method>"
"<method name='AboutToShowGroup'><arg type='ai' direction='in'/><arg type='ai' direction='out'/><arg type='ai' direction='out'/></method>"
"<signal name='LayoutUpdated'><arg type='u'/><arg type='i'/></signal>"
"<signal name='ItemsPropertiesUpdated'><arg type='a(ia{sv})'/><arg type='a(ias)'/></signal>"
"</interface><interface name='" APP ".Tray'>"
"<method name='Window'><arg type='s' direction='in'/></method></interface></node>";

/* ---------- starting the Python jobs ---------- */
static GSubprocess *job(GSubprocessFlags flags, const char *a, const char *b, const char *c, const char *d)
{
    g_autofree char *path = g_build_filename(src, "hm_tray_do.py", NULL);
    g_autoptr(GError) err = NULL;
    GSubprocess *p = g_subprocess_new(flags, &err, "/usr/bin/python3", "-I", path, a, b, c, d, NULL);
    if (!p) g_printerr("hypermouse: %s\n", err->message);
    return p;
}

static void act(const char *what, const char *arg)
{
    g_autoptr(GSubprocess) p = job(G_SUBPROCESS_FLAGS_NONE, what, arg, NULL, NULL);
}

/* ---------- which profile ---------- */
static void free_profile(gpointer d)
{
    Profile *p = d;
    g_free(p->name);
    g_ptr_array_unref(p->classes);
    g_ptr_array_unref(p->patterns);
    g_free(p);
}

static const char *current(void)         /* programs first, then "everywhere" - the order hm_tray_do.py lists them in */
{
    for (guint i = 0; profiles && i < profiles->len; i++) {
        Profile *p = profiles->pdata[i];
        if (p->everywhere) return p->name;
        if (!win) continue;
        for (guint k = 0; k < p->classes->len; k++) if (!strcmp(p->classes->pdata[k], win)) return p->name;
        for (guint k = 0; k < p->patterns->len; k++) if (g_regex_match(p->patterns->pdata[k], win, 0, NULL)) return p->name;
    }
    return "";
}

static void refresh_icon(void)
{
    const char *o = "/StatusNotifierItem", *i = "org.kde.StatusNotifierItem";
    rev++;
    g_dbus_connection_emit_signal(bus, NULL, o, i, "NewIcon", NULL, NULL);
    g_dbus_connection_emit_signal(bus, NULL, o, i, "NewStatus", g_variant_new("(s)", visible ? "Active" : "Passive"), NULL);
    g_dbus_connection_emit_signal(bus, NULL, o, i, "NewToolTip", NULL, NULL);
    g_dbus_connection_emit_signal(bus, NULL, "/MenuBar", "com.canonical.dbusmenu", "LayoutUpdated",
                                  g_variant_new("(ui)", rev, 0), NULL);
}

static gboolean settle(gpointer u);

static void switch_done(GObject *p, GAsyncResult *r, gpointer u)
{
    g_subprocess_wait_finish(G_SUBPROCESS(p), r, NULL);
    busy = FALSE;
    settle(NULL);
}

/* Something may have changed: bring the menu and hm_tray_do.py up to date. One job at a time, always to the latest. */
static gboolean settle(gpointer u)
{
    static char *shown; static gboolean shown_on;
    if (!u && settle_id) g_source_remove(settle_id);
    settle_id = 0;
    if (quitting) return G_SOURCE_REMOVE;
    const char *cur = current();
    if (g_strcmp0(shown, cur) || shown_on != on) {
        g_free(shown);
        shown = g_strdup(cur);
        shown_on = on;
        refresh_icon();
    }
    if (busy || (!strcmp(done_name, cur) && !(lights && (dirty || done_on != on)))) return G_SOURCE_REMOVE;
    g_autoptr(GSubprocess) p = job(G_SUBPROCESS_FLAGS_NONE, "switch", done_name, cur, on ? "on" : "off");
    g_free(done_name);
    done_name = g_strdup(cur);
    done_on = on;
    dirty = FALSE;
    if (p) { busy = TRUE; g_subprocess_wait_async(p, NULL, switch_done, NULL); }
    return G_SOURCE_REMOVE;
}

static void settle_soon(void)            /* Alt+Tab and restarts pass through states nobody wants to see */
{
    if (settle_id) g_source_remove(settle_id);
    settle_id = g_timeout_add(250, settle, GINT_TO_POINTER(1));
}

static void set_window(const char *cls)
{
    if (cls && !*cls) cls = NULL;
    if (!g_strcmp0(cls, win)) return;
    g_free(win);
    win = g_strdup(cls);
    settle_soon();
}

/* ---------- GNOME: the shell says when another program comes to the front; the xremap extension knows which ---------- */
static guint question;

static void on_class(GObject *c, GAsyncResult *r, gpointer u)
{
    g_autoptr(GVariant) v = g_dbus_connection_call_finish(bus, r, NULL);
    /* with no window in front the shell doesn't answer at all: that question times out, maybe after a newer answer */
    if (GPOINTER_TO_UINT(u) != question) return;
    const char *cls = NULL;
    if (v) g_variant_get(v, "(&s)", &cls);
    set_window(cls);
}

static gboolean gnome_ask(gpointer u)
{
    ask_id = 0;
    g_dbus_connection_call(bus, "org.gnome.Shell", "/com/k0kubun/Xremap", "com.k0kubun.Xremap", "WMClass", NULL,
                           G_VARIANT_TYPE("(s)"), G_DBUS_CALL_FLAGS_NONE, 1000, NULL, on_class, GUINT_TO_POINTER(++question));
    return G_SOURCE_REMOVE;
}

static void on_gnome(GDBusConnection *c, const char *s, const char *o, const char *i, const char *n, GVariant *v, gpointer u)
{
    if (ask_id) g_source_remove(ask_id);
    ask_id = g_timeout_add(100, gnome_ask, NULL);
}

static void on_shell(GDBusConnection *c, const char *n, const char *owner, gpointer u)
{
    on_gnome(NULL, NULL, NULL, NULL, NULL, NULL, NULL);
}

/* ---------- KDE: a three-line KWin script calls us when another window comes to the front (Plasma 5 and 6) ---------- */
static const char KWIN_JS[] =
"function f(w) { callDBus('" APP ".Tray', '/Tray', '" APP ".Tray', 'Window', w && w.resourceClass ? String(w.resourceClass) : ''); }\n"
"if (workspace.windowActivated) { workspace.windowActivated.connect(f); f(workspace.activeWindow); }\n"
"else { workspace.clientActivated.connect(f); f(workspace.activeClient); }\n";

static GVariant *kwin(const char *method, GVariant *args)
{
    return g_dbus_connection_call_sync(bus, "org.kde.KWin", "/Scripting", "org.kde.kwin.Scripting", method, args,
                                       NULL, G_DBUS_CALL_FLAGS_NO_AUTO_START, 2000, NULL, NULL);
}

static void kwin_unload(void)
{
    g_autoptr(GVariant) r = kwin("unloadScript", g_variant_new("(s)", KWIN_SCRIPT));
}

static void on_kwin(GDBusConnection *c, const char *n, const char *owner, gpointer u)
{
    g_autofree char *file = g_build_filename(g_get_user_runtime_dir(), KWIN_SCRIPT ".js", NULL);
    g_autoptr(GError) err = NULL;
    if (!g_file_set_contents(file, KWIN_JS, -1, &err)) { g_printerr("hypermouse: %s\n", err->message); return; }
    kwin_unload();
    g_autoptr(GVariant) a = kwin("loadScript", g_variant_new("(ss)", file, KWIN_SCRIPT));
    g_autoptr(GVariant) b = kwin("start", NULL);
    if (!a || !b) g_printerr("hypermouse: KWin didn't take the focus script\n");
}

/* ---------- the others: a little program or socket that writes a line when the focus moves ---------- */
static void stream_start(void);

static gboolean stream_again(gpointer u) { stream_start(); return G_SOURCE_REMOVE; }

static void on_answer(GObject *p, GAsyncResult *r, gpointer x11)
{
    g_autofree char *out = NULL;
    g_subprocess_communicate_utf8_finish(G_SUBPROCESS(p), r, &out, NULL, NULL);
    if (!out) return set_window(NULL);
    g_strchomp(out);
    if (!x11) return set_window(out);
    char *end = strrchr(out, '"');                        /* WM_CLASS(STRING) = "instance", "Class" */
    if (!end) return set_window(NULL);
    *end = 0;
    char *start = strrchr(out, '"');
    set_window(start ? start + 1 : NULL);
}

static gboolean ask_active(gpointer u)                     /* sway, niri */
{
    ask_id = 0;
    g_autoptr(GSubprocess) p = job(G_SUBPROCESS_FLAGS_STDOUT_PIPE, "active", NULL, NULL, NULL);
    if (p) g_subprocess_communicate_utf8_async(p, NULL, NULL, on_answer, NULL);
    return G_SOURCE_REMOVE;
}

static void on_line(const char *l)
{
    if (!strcmp(desk, "hyprland")) {
        if (g_str_has_prefix(l, "activewindow>>")) {
            g_autofree char *cls = g_strndup(l + 14, strcspn(l + 14, ","));
            set_window(cls);
        }
    } else if (!strcmp(desk, "x11")) {
        const char *id = strstr(l, "# 0x");
        g_autofree char *w = id ? g_strndup(id + 2, strcspn(id + 2, ", \n")) : NULL;
        if (!w || !strcmp(w, "0x0")) return set_window(NULL);
        g_autoptr(GSubprocess) p = g_subprocess_new(G_SUBPROCESS_FLAGS_STDOUT_PIPE | G_SUBPROCESS_FLAGS_STDERR_SILENCE,
                                                    NULL, "xprop", "-id", w, "WM_CLASS", NULL);
        if (p) g_subprocess_communicate_utf8_async(p, NULL, NULL, on_answer, GINT_TO_POINTER(1));
    } else if (strcmp(desk, "niri") ? strstr(l, "focus") || strstr(l, "close") : strstr(l, "WindowFocusChanged") != NULL) {
        if (ask_id) g_source_remove(ask_id);
        ask_id = g_timeout_add(150, ask_active, NULL);
    }
}

static void on_read(GObject *o, GAsyncResult *r, gpointer keep)
{
    GDataInputStream *in = G_DATA_INPUT_STREAM(o);
    g_autofree char *l = g_data_input_stream_read_line_finish(in, r, NULL, NULL);
    if (l) {
        on_line(l);
        g_data_input_stream_read_line_async(in, G_PRIORITY_DEFAULT, NULL, on_read, keep);
        return;
    }
    g_object_unref(in);
    g_object_unref(keep);
    g_timeout_add_seconds(10, stream_again, NULL);         /* the desktop restarted? */
}

static void stream_start(void)
{
    GInputStream *in = NULL;
    GObject *keep = NULL;
    if (!strcmp(desk, "hyprland")) {
        const char *sig = g_getenv("HYPRLAND_INSTANCE_SIGNATURE");
        g_autofree char *path = g_build_filename(g_get_user_runtime_dir(), "hypr", sig, ".socket2.sock", NULL);
        if (!g_file_test(path, G_FILE_TEST_EXISTS)) { g_free(path); path = g_build_filename("/tmp/hypr", sig, ".socket2.sock", NULL); }
        g_autoptr(GSocketClient) cl = g_socket_client_new();
        g_autoptr(GSocketAddress) ad = g_unix_socket_address_new(path);
        GSocketConnection *c = g_socket_client_connect(cl, G_SOCKET_CONNECTABLE(ad), NULL, NULL);
        if (c) { keep = G_OBJECT(c); in = g_io_stream_get_input_stream(G_IO_STREAM(c)); }
    } else {
        const char *sway[] = { "swaymsg", "-r", "-m", "-t", "subscribe", "[\"window\",\"workspace\"]", NULL };
        const char *niri[] = { "niri", "msg", "-j", "event-stream", NULL };
        const char *x11[] = { "xprop", "-root", "-spy", "_NET_ACTIVE_WINDOW", NULL };
        const char **cmd = !strcmp(desk, "sway") ? sway : !strcmp(desk, "niri") ? niri : x11;
        g_autoptr(GError) err = NULL;
        GSubprocess *p = g_subprocess_newv(cmd, G_SUBPROCESS_FLAGS_STDOUT_PIPE | G_SUBPROCESS_FLAGS_STDERR_SILENCE, &err);
        if (!p) { g_printerr("hypermouse: %s\n", err->message); return; }    /* not installed: no profiles per program */
        keep = G_OBJECT(p);
        in = g_subprocess_get_stdout_pipe(p);
        if (cmd == sway) ask_id = g_timeout_add(150, ask_active, NULL);
    }
    if (!in) { g_timeout_add_seconds(10, stream_again, NULL); return; }
    GDataInputStream *d = g_data_input_stream_new(in);
    g_filter_input_stream_set_close_base_stream(G_FILTER_INPUT_STREAM(d), FALSE);
    g_data_input_stream_read_line_async(d, G_PRIORITY_DEFAULT, NULL, on_read, keep);
}

static void watch_focus(void)            /* only when some profile belongs to a program */
{
    if (source_on) return;
    source_on = TRUE;
    if (!strcmp(desk, "gnome")) {
        g_dbus_connection_signal_subscribe(bus, "org.gnome.Shell", "org.gnome.Shell.Introspect", NULL,
                                           "/org/gnome/Shell/Introspect", NULL, 0, on_gnome, NULL, NULL);
        g_bus_watch_name_on_connection(bus, "org.gnome.Shell", G_BUS_NAME_WATCHER_FLAGS_NONE, on_shell, NULL, NULL, NULL);
    } else if (!strcmp(desk, "kde"))
        g_bus_watch_name_on_connection(bus, "org.kde.KWin", G_BUS_NAME_WATCHER_FLAGS_NONE, on_kwin, NULL, NULL, NULL);
    else if (!strcmp(desk, "hyprland") || !strcmp(desk, "sway") || !strcmp(desk, "niri") || !strcmp(desk, "x11"))
        stream_start();
}

/* ---------- is the mouse service running? systemd says so ---------- */
static void on_unit(GDBusConnection *c, const char *s, const char *o, const char *i, const char *n, GVariant *v, gpointer u)
{
    g_autoptr(GVariant) props = g_variant_get_child_value(v, 1);
    const char *st = NULL;
    if (!g_variant_lookup(props, "ActiveState", "&s", &st)) return;
    on = !strcmp(st, "active");
    settle_soon();
}

static void watch_service(void)
{
    const char *sd = "org.freedesktop.systemd1";
    g_dbus_connection_signal_subscribe(bus, sd, "org.freedesktop.DBus.Properties", "PropertiesChanged", UNIT,
                                       "org.freedesktop.systemd1.Unit", 0, on_unit, NULL, NULL);
    g_autoptr(GVariant) a = g_dbus_connection_call_sync(bus, sd, "/org/freedesktop/systemd1", "org.freedesktop.systemd1.Manager",
        "Subscribe", NULL, NULL, G_DBUS_CALL_FLAGS_NONE, 2000, NULL, NULL);
    g_autoptr(GVariant) b = g_dbus_connection_call_sync(bus, sd, UNIT, "org.freedesktop.DBus.Properties", "Get",
        g_variant_new("(ss)", "org.freedesktop.systemd1.Unit", "ActiveState"), G_VARIANT_TYPE("(v)"),
        G_DBUS_CALL_FLAGS_NONE, 2000, NULL, NULL);
    if (!b) return;
    g_autoptr(GVariant) v = NULL;
    g_variant_get(b, "(v)", &v);
    on = !strcmp(g_variant_get_string(v, NULL), "active");
}

/* ---------- settings and profiles, as hm_tray_do.py lists them ---------- */
static void take_info(const char *text)
{
    g_auto(GStrv) lines = g_strsplit(text, "\n", -1);
    GPtrArray *ps = g_ptr_array_new_with_free_func(free_profile);
    gboolean programs = FALSE;
    for (int i = 0, l = 0; lines[i]; i++) {
        g_auto(GStrv) f = g_strsplit(lines[i], "\t", -1);
        guint n = g_strv_length(f);
        if (n >= 2 && !strcmp(f[0], "L") && l < N_LABELS) { g_free(labels[l]); labels[l++] = g_strdup(f[1]); }
        else if (n >= 5 && !strcmp(f[0], "S")) {
            visible = f[1][0] == '1';
            notices = f[2][0] == '1';
            lights = f[3][0] == '1';
            g_free(desk);
            desk = g_strdup(f[4]);
        } else if (n >= 3 && !strcmp(f[0], "P")) {
            Profile *p = g_new0(Profile, 1);
            p->everywhere = f[1][0] == '1';
            p->name = g_strdup(f[2]);
            p->classes = g_ptr_array_new_with_free_func(g_free);
            p->patterns = g_ptr_array_new_with_free_func((GDestroyNotify)g_regex_unref);
            programs |= !p->everywhere;
            for (guint k = 3; k < n; k++) {
                size_t len = strlen(f[k]);
                g_ptr_array_add(p->classes, g_strdup(f[k]));
                if (len > 2 && f[k][0] == '/' && f[k][len - 1] == '/') {          /* an entry between slashes is a pattern */
                    g_autofree char *rx = g_strndup(f[k] + 1, len - 2);
                    GRegex *g = g_regex_new(rx, 0, 0, NULL);
                    if (g) g_ptr_array_add(p->patterns, g);
                }
            }
            g_ptr_array_add(ps, p);
        }
    }
    if (profiles) g_ptr_array_unref(profiles);
    profiles = ps;
    dirty = TRUE;
    if (programs && desk) watch_focus();
}

static void on_info(GObject *p, GAsyncResult *r, gpointer u)
{
    g_autofree char *out = NULL;
    g_subprocess_communicate_utf8_finish(G_SUBPROCESS(p), r, &out, NULL, NULL);
    if (!out || !strstr(out, "\nS\t")) return;
    take_info(out);
    refresh_icon();
    settle_soon();
}

static gboolean read_store(gpointer u)
{
    store_id = 0;
    g_autoptr(GSubprocess) p = job(G_SUBPROCESS_FLAGS_STDOUT_PIPE, "info", NULL, NULL, NULL);
    if (p) g_subprocess_communicate_utf8_async(p, NULL, NULL, on_info, NULL);
    return G_SOURCE_REMOVE;
}

static void on_store(GFileMonitor *m, GFile *f, GFile *o, GFileMonitorEvent e, gpointer u)
{
    if (store_id) g_source_remove(store_id);
    store_id = g_timeout_add(250, read_store, NULL);
}

/* ---------- the menu ---------- */
static void quit_done(GObject *p, GAsyncResult *r, gpointer u)
{
    g_subprocess_wait_finish(G_SUBPROCESS(p), r, NULL);
    g_main_loop_quit(loop);
}

static void clicked(int id)
{
    if (id == 3) act("toggle", NULL);
    else if (id == 4) act("notify", notices ? "off" : "on");
    else if (id == 6) act("open", NULL);
    else if (id == 7 && !quitting) {
        g_autoptr(GSubprocess) p = job(G_SUBPROCESS_FLAGS_NONE, "quit", NULL, NULL, NULL);
        quitting = TRUE;
        if (p) g_subprocess_wait_async(p, NULL, quit_done, NULL);
    }
}

static const char *icon(void) { return on ? APP : "action-unavailable-symbolic"; }

static GVariant *props(int id)
{
    GVariantBuilder b;
    g_variant_builder_init(&b, G_VARIANT_TYPE_VARDICT);
    if (id == 0) g_variant_builder_add(&b, "{sv}", "children-display", g_variant_new_string("submenu"));
    else if (id == 2 || id == 5) g_variant_builder_add(&b, "{sv}", "type", g_variant_new_string("separator"));
    else {
        static const int at[] = { 0, 0, 0, L_ON, L_NOTIFY, 0, L_OPEN, L_QUIT };
        g_autofree char *text = NULL;
        if (id == 1) {
            const char *cur = current();
            if (on && *cur) {
                g_auto(GStrv) half = g_strsplit(labels[L_ACTIVE], "{}", 2);
                text = g_strconcat(half[0] ? half[0] : "", cur, half[0] ? half[1] : NULL, NULL);
            } else text = g_strdup(labels[on ? L_NONE : L_OFF]);
        } else text = g_strdup(labels[at[id]]);
        g_auto(GStrv) parts = g_strsplit(text, "_", -1);                   /* "_" would underline the next letter */
        g_variant_builder_add(&b, "{sv}", "label", g_variant_new_take_string(g_strjoinv("__", parts)));
        g_variant_builder_add(&b, "{sv}", "enabled", g_variant_new_boolean(id != 1));
        g_variant_builder_add(&b, "{sv}", "visible", g_variant_new_boolean(TRUE));
        if (id == 3 || id == 4) {
            g_variant_builder_add(&b, "{sv}", "toggle-type", g_variant_new_string("checkmark"));
            g_variant_builder_add(&b, "{sv}", "toggle-state", g_variant_new_int32(id == 3 ? on : notices));
        }
    }
    return g_variant_builder_end(&b);
}

static void on_call(GDBusConnection *c, const char *s, const char *path, const char *iface, const char *m,
                    GVariant *args, GDBusMethodInvocation *inv, gpointer u)
{
    GVariant *out = NULL;
    GVariantBuilder b;
    if (!strcmp(m, "Activate") || !strcmp(m, "SecondaryActivate")) clicked(6);
    else if (!strcmp(m, "Window")) {
        const char *cls;
        g_variant_get(args, "(&s)", &cls);
        set_window(cls);
    } else if (!strcmp(m, "GetLayout")) {
        int parent;
        g_variant_get_child(args, 0, "i", &parent);
        if (parent < 0 || parent >= N_ITEMS) parent = 0;
        g_variant_builder_init(&b, G_VARIANT_TYPE("av"));
        if (parent == 0)
            for (int i = 1; i < N_ITEMS; i++)
                g_variant_builder_add(&b, "v", g_variant_new("(i@a{sv}@av)", i, props(i),
                                                             g_variant_new_array(G_VARIANT_TYPE_VARIANT, NULL, 0)));
        out = g_variant_new("(u(i@a{sv}av))", rev, parent, props(parent), &b);
    } else if (!strcmp(m, "GetGroupProperties")) {
        g_autoptr(GVariant) ids = g_variant_get_child_value(args, 0);
        gsize n = g_variant_n_children(ids);
        g_variant_builder_init(&b, G_VARIANT_TYPE("a(ia{sv})"));
        for (int i = 0; i < N_ITEMS; i++) {
            gboolean want = n == 0;
            for (gsize k = 0; k < n && !want; k++) { int id; g_variant_get_child(ids, k, "i", &id); want = id == i; }
            if (want) g_variant_builder_add(&b, "(i@a{sv})", i, props(i));
        }
        out = g_variant_new("(a(ia{sv}))", &b);
    } else if (!strcmp(m, "GetProperty")) {
        int id; const char *key;
        g_variant_get(args, "(i&s)", &id, &key);
        g_autoptr(GVariant) p = g_variant_ref_sink(props(id >= 0 && id < N_ITEMS ? id : 0));
        GVariant *v = g_variant_lookup_value(p, key, NULL);
        out = g_variant_new("(v)", v ? v : g_variant_new_string(""));
        if (v) g_variant_unref(v);
    } else if (!strcmp(m, "Event")) {
        int id; const char *ev;
        g_variant_get_child(args, 0, "i", &id);
        g_variant_get_child(args, 1, "&s", &ev);
        if (!strcmp(ev, "clicked")) clicked(id);
    } else if (!strcmp(m, "EventGroup")) {
        g_autoptr(GVariant) evs = g_variant_get_child_value(args, 0);
        for (gsize k = 0; k < g_variant_n_children(evs); k++) {
            g_autoptr(GVariant) e = g_variant_get_child_value(evs, k);
            int id; const char *ev;
            g_variant_get_child(e, 0, "i", &id);
            g_variant_get_child(e, 1, "&s", &ev);
            if (!strcmp(ev, "clicked")) clicked(id);
        }
        out = g_variant_new("(ai)", NULL);
    } else if (!strcmp(m, "AboutToShow")) out = g_variant_new("(b)", FALSE);
    else if (!strcmp(m, "AboutToShowGroup")) out = g_variant_new("(aiai)", NULL, NULL);
    g_dbus_method_invocation_return_value(inv, out);
}

static GVariant *on_get(GDBusConnection *c, const char *s, const char *path, const char *iface, const char *p,
                        GError **err, gpointer u)
{
    gboolean menu = !strcmp(iface, "com.canonical.dbusmenu");
    if (!strcmp(p, "Version")) return g_variant_new_uint32(3);
    if (!strcmp(p, "TextDirection")) return g_variant_new_string("ltr");
    if (!strcmp(p, "IconThemePath")) return g_variant_new_strv(NULL, 0);
    if (!strcmp(p, "Status")) return g_variant_new_string(menu ? "normal" : visible ? "Active" : "Passive");
    if (!strcmp(p, "Category")) return g_variant_new_string("ApplicationStatus");
    if (!strcmp(p, "Id")) return g_variant_new_string("hypermouse");
    if (!strcmp(p, "Title")) return g_variant_new_string("Hypermouse");
    if (!strcmp(p, "IconName")) return g_variant_new_string(icon());
    if (!strcmp(p, "ItemIsMenu")) return g_variant_new_boolean(FALSE);
    if (!strcmp(p, "Menu")) return g_variant_new_object_path("/MenuBar");
    return g_variant_new("(sa(iiay)ss)", icon(), NULL, "Hypermouse", on ? current() : labels[L_OFF]);      /* ToolTip */
}

static void on_watcher(GDBusConnection *c, const char *n, const char *owner, gpointer u)
{
    g_dbus_connection_call(bus, "org.kde.StatusNotifierWatcher", "/StatusNotifierWatcher", "org.kde.StatusNotifierWatcher",
                           "RegisterStatusNotifierItem", g_variant_new("(s)", name), NULL, 0, -1, NULL, NULL, NULL);
}

static void on_name_lost(GDBusConnection *c, const char *n, gpointer u)
{
    g_main_loop_quit(loop);                                /* one helper is enough */
}

static gboolean on_term(gpointer u) { g_main_loop_quit(loop); return G_SOURCE_REMOVE; }

int main(int argc, char **argv)
{
    if (argc == 2 && !strcmp(argv[1], "--check")) return 0;        /* "can this run here?" */
    if (argc != 2) { g_printerr("usage: hypermouse-helper SRC\n"); return 2; }
    src = argv[1];
    store = g_build_filename(g_get_user_config_dir(), "hypermouse", "profiles.json", NULL);
    done_name = g_strdup("");
    static const char *en[N_LABELS] = { "No profile active", "Mouse bindings are OFF", "Active: {}", "Mouse bindings on", "Profile notices", "Open", "Quit" };
    for (int i = 0; i < N_LABELS; i++) labels[i] = g_strdup(en[i]);
    g_autoptr(GError) err = NULL;
    bus = g_bus_get_sync(G_BUS_TYPE_SESSION, NULL, &err);
    if (!bus) { g_printerr("hypermouse: %s\n", err->message); return 1; }
    loop = g_main_loop_new(NULL, FALSE);
    g_unix_signal_add(SIGTERM, on_term, NULL);
    g_unix_signal_add(SIGINT, on_term, NULL);

    static const GDBusInterfaceVTable vt = { on_call, on_get, NULL, { 0 } };
    GDBusNodeInfo *node = g_dbus_node_info_new_for_xml(XML, &err);
    if (!node) { g_printerr("hypermouse: %s\n", err->message); return 1; }
    g_dbus_connection_register_object(bus, "/StatusNotifierItem", node->interfaces[0], &vt, NULL, NULL, NULL);
    g_dbus_connection_register_object(bus, "/MenuBar", node->interfaces[1], &vt, NULL, NULL, NULL);
    g_dbus_connection_register_object(bus, "/Tray", node->interfaces[2], &vt, NULL, NULL, NULL);
    g_bus_own_name_on_connection(bus, APP ".Tray", G_BUS_NAME_OWNER_FLAGS_DO_NOT_QUEUE, NULL, on_name_lost, NULL, NULL);

    watch_service();
    g_autoptr(GFile) f = g_file_new_for_path(store);
    GFileMonitor *mon = g_file_monitor_file(f, G_FILE_MONITOR_NONE, NULL, NULL);
    if (mon) g_signal_connect(mon, "changed", G_CALLBACK(on_store), NULL);
    g_autoptr(GSubprocess) p = job(G_SUBPROCESS_FLAGS_STDOUT_PIPE, "info", NULL, NULL, NULL);
    g_autofree char *out = NULL;
    if (p && g_subprocess_communicate_utf8(p, NULL, NULL, &out, NULL, NULL) && out) take_info(out);
    settle_soon();

    name = g_strdup_printf("org.kde.StatusNotifierItem-%d-1", (int)getpid());
    g_bus_own_name_on_connection(bus, name, G_BUS_NAME_OWNER_FLAGS_NONE, NULL, NULL, NULL, NULL);
    /* (re)register whenever a panel that shows such icons appears - e.g. after the shell restarts */
    g_bus_watch_name_on_connection(bus, "org.kde.StatusNotifierWatcher", G_BUS_NAME_WATCHER_FLAGS_NONE, on_watcher, NULL, NULL, NULL);
    g_main_loop_run(loop);
    if (source_on && !strcmp(desk, "kde")) kwin_unload();
    g_dbus_connection_flush_sync(bus, NULL, NULL);
    return 0;
}
