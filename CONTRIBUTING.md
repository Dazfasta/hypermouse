# Contributing

Thanks for helping Hypermouse!

## Translations

Every language is a plain text file in [`src/locale/`](src/locale): one translation per line, in the
same order as the English texts in the `SV` dictionary in [`src/hm_i18n.py`](src/hm_i18n.py).

- **Fix a translation:** edit the line and open a pull request.
- **New language:** copy `src/locale/de.txt` to `src/locale/<code>.txt` (e.g. `it.txt`, `pt_BR.txt`),
  translate every line, keep `{}` placeholders, and add the language's own name to `NAMES` in `hm_i18n.py`.

## Desktops

Window detection lives in `open_windows()` / `active_window()` in [`src/hm_common.py`](src/hm_common.py).
Reports and fixes for KDE, Hyprland, Sway, niri, X11 and others are very welcome.

## Code

Plain Python 3 + GTK 4 / libadwaita, no build step. Run it from the source folder:

```sh
HYPERMOUSE_LIB=$PWD/src ./bin/hypermouse
```

Please describe how you tested your change (desktop, mouse).
