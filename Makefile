PREFIX ?= /usr
DESTDIR ?=
LIB = $(PREFIX)/share/hypermouse
UDEVDIR ?= $(PREFIX)/lib/udev/rules.d
UNITDIR ?= $(PREFIX)/lib/systemd/user
AUTOSTARTDIR ?= /etc/xdg/autostart

install:
	install -Dm755 bin/hypermouse $(DESTDIR)$(PREFIX)/bin/hypermouse
	sed -i 's|/usr/share/hypermouse|$(LIB)|' $(DESTDIR)$(PREFIX)/bin/hypermouse
	install -Dm644 src/hm_common.py $(DESTDIR)$(LIB)/hm_common.py
	install -Dm644 src/hm_onboard.py $(DESTDIR)$(LIB)/hm_onboard.py
	install -Dm644 src/hm_i18n.py $(DESTDIR)$(LIB)/hm_i18n.py
	install -Dm644 -t $(DESTDIR)$(LIB)/locale src/locale/*.txt
	install -Dm755 src/hypermouse.py $(DESTDIR)$(LIB)/hypermouse.py
	install -Dm755 src/hm-daemon.py $(DESTDIR)$(LIB)/hm-daemon.py
	install -Dm755 src/hm-tray.py $(DESTDIR)$(LIB)/hm-tray.py
	install -Dm644 src/hm_tray_do.py $(DESTDIR)$(LIB)/hm_tray_do.py
	rm -f $(DESTDIR)$(LIB)/hypermouse-helper-*
	# the small tray helper; without it the tray runs in Python
	-sh helper/build.sh $(DESTDIR)$(LIB) 2>/dev/null || { [ "$(PREFIX)" = /usr/local ] && sh helper/fetch.sh $(DESTDIR)$(LIB); }
	install -Dm755 src/hm-turbo.py $(DESTDIR)$(LIB)/hm-turbo.py
	install -Dm644 data/io.github.dazfasta.Hypermouse.desktop $(DESTDIR)$(PREFIX)/share/applications/io.github.dazfasta.Hypermouse.desktop
	install -Dm644 data/io.github.dazfasta.Hypermouse.svg $(DESTDIR)$(PREFIX)/share/icons/hicolor/scalable/apps/io.github.dazfasta.Hypermouse.svg
	install -dm755 $(DESTDIR)$(UNITDIR)
	sed 's|@LIB@|$(LIB)|' data/hypermouse.service > $(DESTDIR)$(UNITDIR)/hypermouse.service
	sed 's|@LIB@|$(LIB)|' data/hypermouse-tray.service > $(DESTDIR)$(UNITDIR)/hypermouse-tray.service
	install -Dm755 data/hm-login.sh $(DESTDIR)$(LIB)/hm-login.sh
	install -dm755 $(DESTDIR)$(AUTOSTARTDIR)
	sed 's|@LIB@|$(LIB)|' data/hypermouse-login.desktop > $(DESTDIR)$(AUTOSTARTDIR)/hypermouse-login.desktop
	chmod 644 $(DESTDIR)$(AUTOSTARTDIR)/hypermouse-login.desktop
	install -Dm644 data/70-hypermouse.rules $(DESTDIR)$(UDEVDIR)/70-hypermouse.rules
	install -Dm644 LICENSE $(DESTDIR)$(PREFIX)/share/licenses/hypermouse/LICENSE

uninstall:
	rm -rf $(DESTDIR)$(LIB)
	rm -f $(DESTDIR)$(PREFIX)/bin/hypermouse \
	      $(DESTDIR)$(PREFIX)/share/applications/io.github.dazfasta.Hypermouse.desktop \
	      $(DESTDIR)$(PREFIX)/share/icons/hicolor/scalable/apps/io.github.dazfasta.Hypermouse.svg \
	      $(DESTDIR)$(UNITDIR)/hypermouse.service \
	      $(DESTDIR)$(UNITDIR)/hypermouse-tray.service \
	      $(DESTDIR)$(AUTOSTARTDIR)/hypermouse-login.desktop \
	      $(DESTDIR)$(UDEVDIR)/70-hypermouse.rules
	rm -rf $(DESTDIR)$(PREFIX)/share/licenses/hypermouse

.PHONY: install uninstall
