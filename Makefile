CC ?= cc
CFLAGS ?= -O2 -Wall -Wextra
FILTERDIR = /Library/Printers/SEWOOOpen/SLKTS100
PPDDIR = /Library/Printers/PPDs/Contents/Resources
PPD = SEWOO-SLK-TS100-Open.ppd

all: rastertots100

rastertots100: rastertots100.c
	$(CC) $(CPPFLAGS) $(CFLAGS) -o $@ $< $(LDFLAGS) -lcups -lm

install: rastertots100
	install -d -o root -g wheel -m 755 "$(DESTDIR)$(FILTERDIR)" "$(DESTDIR)$(PPDDIR)"
	install -o root -g wheel -m 755 rastertots100 "$(DESTDIR)$(FILTERDIR)/rastertots100"
	install -o root -g wheel -m 644 "$(PPD)" "$(DESTDIR)$(PPDDIR)/$(PPD)"

uninstall:
	rm -f "$(DESTDIR)$(FILTERDIR)/rastertots100" "$(DESTDIR)$(PPDDIR)/$(PPD)"

.PHONY: all install uninstall
