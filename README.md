# NVDA Ghost Window Focus Fix

**Italiano** | [English below](#english)

## Il problema

NVDA a volte "perde" il focus su una finestra invisibile/fantasma — capita spontaneamente con l'app desktop di Google Drive, ma anche con Notepad++, Chrome, Explorer e probabilmente altre applicazioni. Il sintomo tipico: si preme un tasto o si cambia finestra, e NVDA resta silenzioso o bloccato su un oggetto non più visibile a schermo.

È un problema noto e documentato da anni nel repository ufficiale di NVDA (si vedano ad esempio le issue [#8389](https://github.com/nvaccess/nvda/issues/8389) e [#15868](https://github.com/nvaccess/nvda/issues/15868)), mai risolto alla radice dal team di sviluppo principale.

## La soluzione

Questo global plugin rileva automaticamente quando il focus finisce su una finestra che **non è realmente visibile sullo schermo** — usando il metodo tecnico raccomandato da Microsoft stessa ([blog ufficiale "The Old New Thing"](https://devblogs.microsoft.com/oldnewthing/20200302-00/?p=103507)): combinare il controllo standard `IsWindowVisible` con il controllo dello stato "cloaked" (`DWMWA_CLOAKED`), perché il primo da solo non è sufficiente su Windows 10/11 con desktop virtuali.

Quando rileva una finestra fantasma, il plugin scorre lo stack delle finestre del desktop virtuale corrente e sposta automaticamente il focus sulla prima finestra realmente visibile e utilizzabile.

Include anche una scorciatoia manuale di emergenza (`NVDA+Control+F9`) per i rari casi non coperti dal rilevamento automatico — ispirata da una richiesta della community NVDA ([issue #15868](https://github.com/nvaccess/nvda/issues/15868)).

## Installazione

1. Copia `ghostWindowFix.py` nella cartella `globalPlugins` della tua configurazione NVDA:
   `%APPDATA%\nvda\globalPlugins\`
2. Riavvia NVDA.

## Compatibilità

Testato su NVDA 2026.1.1, Windows 11 25H2. Dovrebbe funzionare su versioni precedenti di NVDA/Windows 10+ senza modifiche, essendo basato su API Windows standard (`user32`, `dwmapi`).

## Licenza

GPL v2, stessa licenza di NVDA.

## Contributi

Segnalazioni e miglioramenti benvenuti tramite Issues o Pull Request.

---

<a name="english"></a>
## English

### The problem

NVDA sometimes "loses" focus on an invisible/ghost window — it happens spontaneously with the Google Drive desktop app, but also with Notepad++, Chrome, Explorer, and likely other applications. Typical symptom: you press a key or switch windows, and NVDA stays silent or stuck on an object no longer visible on screen.

This is a known issue, documented for years in NVDA's own official repository (see e.g. issues [#8389](https://github.com/nvaccess/nvda/issues/8389) and [#15868](https://github.com/nvaccess/nvda/issues/15868)), never fixed at the root by the core dev team.

### The fix

This global plugin automatically detects when focus lands on a window that is **not genuinely visible on screen** — using the technique recommended by Microsoft itself (["The Old New Thing" official blog](https://devblogs.microsoft.com/oldnewthing/20200302-00/?p=103507)): combining the standard `IsWindowVisible` check with the "cloaked" state check (`DWMWA_CLOAKED`), since the former alone is insufficient on Windows 10/11 with virtual desktops.

When a ghost window is detected, the plugin walks the current virtual desktop's window stack and automatically moves focus to the first genuinely visible, usable window.

It also includes a manual emergency shortcut (`NVDA+Control+F9`) for rare cases the automatic detection might miss — inspired by an NVDA community feature request ([issue #15868](https://github.com/nvaccess/nvda/issues/15868)).

### Installation

1. Copy `ghostWindowFix.py` into your NVDA config's `globalPlugins` folder:
   `%APPDATA%\nvda\globalPlugins\`
2. Restart NVDA.

### Compatibility

Tested on NVDA 2026.1.1, Windows 11 25H2. Should work on earlier NVDA/Windows 10+ versions unmodified, as it relies on standard Windows APIs (`user32`, `dwmapi`).

### License

GPL v2, same as NVDA.

### Contributing

Bug reports and improvements welcome via Issues or Pull Requests.
