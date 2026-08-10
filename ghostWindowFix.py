import globalPluginHandler
import scriptHandler
import wx
import ctypes
import api
from logHandler import log

DWMWA_CLOAKED = 14  # Costante Windows per l'attributo Cloaked

IGNORED_CLASSES = [
    "Progman",
    "WorkerW",
    "Windows.UI.Core.CoreWindow",
    "Shell_TrayWnd",
    "Shell_SecondaryTrayWnd",
    "NVDAHighlighter",
    "wxWindowNR",
    "SysShadow",
    "tooltips_class32"
]


def _is_window_cloaked(user32, dwmapi, hwnd):
    """Controllo 'cloaked': una finestra puo' risultare IsWindowVisible=True
    pur essendo su un desktop virtuale diverso o comunque non disegnata sullo
    schermo corrente. Metodo raccomandato da Microsoft (blog ufficiale
    'The Old New Thing') e confermato anche dagli ingegneri Chromium come
    fix per lo stesso problema."""
    cloaked = ctypes.c_int(0)
    try:
        dwmapi.DwmGetWindowAttribute(hwnd, DWMWA_CLOAKED, ctypes.byref(cloaked), ctypes.sizeof(cloaked))
    except Exception:
        pass
    return cloaked.value != 0


def _is_genuinely_visible(user32, dwmapi, hwnd):
    """Una finestra e' DAVVERO visibile solo se supera ENTRAMBI i controlli:
    IsWindowVisible normale, E non cloaked. Usare solo IsWindowVisible (come
    faceva la versione precedente di questo plugin) e' insufficiente, per
    stessa ammissione degli ingegneri Microsoft/Chromium."""
    if not hwnd:
        return False
    try:
        if not user32.IsWindowVisible(hwnd):
            return False
    except Exception:
        return False
    return not _is_window_cloaked(user32, dwmapi, hwnd)


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    _is_resolving = False

    def event_gainFocus(self, obj, nextHandler):
        user32 = ctypes.windll.user32
        dwmapi = ctypes.windll.dwmapi

        try:
            hwnd = getattr(obj, "windowHandle", 0)
        except Exception:
            hwnd = 0

        # RILEVAMENTO GENERALIZZATO: non piu' legato a Google Drive
        # specificamente. Qualunque finestra che riceve il focus ma non
        # supera il controllo "davvero visibile" viene trattata come
        # fantasma, indipendentemente dall'app (Drive, Notepad++, Chrome,
        # Explorer, o qualunque altra cosa in futuro).
        is_ghost = False
        if hwnd:
            try:
                is_ghost = not _is_genuinely_visible(user32, dwmapi, hwnd)
            except Exception:
                is_ghost = False

        if is_ghost:
            if not self._is_resolving:
                self._is_resolving = True
                try:
                    app_name = getattr(obj.appModule, "appName", "sconosciuta") if hasattr(obj, "appModule") else "sconosciuta"
                except Exception:
                    app_name = "sconosciuta"
                log.info(f"Finestra fantasma rilevata (app: {app_name}, hwnd: {hwnd}). Attendo 50ms...")
                wx.CallLater(50, self._fixGhostFocus, hwnd)
            return

        # Finestra normale: procediamo
        self._is_resolving = False

        # FIX ANTI-BLOCCO (NOTEPAD++): Assorbiamo eventuali errori COM nativi di NVDA
        try:
            nextHandler()
        except Exception as e:
            log.debugWarning(f"googledrivefs: Errore nativo ignorato durante il nextHandler: {e}")

    def _fixGhostFocus(self, ghost_hwnd):
        if not ghost_hwnd:
            self._is_resolving = False
            return

        user32 = ctypes.windll.user32
        dwmapi = ctypes.windll.dwmapi

        # 1. Spingiamo la finestra fantasma in fondo allo stack
        try:
            user32.SetWindowPos(ghost_hwnd, 1, 0, 0, 0, 0, 19)
        except Exception:
            pass

        # 2. Partiamo dalla cima dello stack di Windows
        hwnd = user32.GetTopWindow(None)
        desktop_hwnd = None  # Piano B

        while hwnd:
            if hwnd != ghost_hwnd and _is_genuinely_visible(user32, dwmapi, hwnd):
                class_name_buf = ctypes.create_unicode_buffer(256)
                user32.GetClassNameW(hwnd, class_name_buf, 256)
                class_name = class_name_buf.value

                if class_name in ("Progman", "WorkerW") and not desktop_hwnd:
                    desktop_hwnd = hwnd

                length = user32.GetWindowTextLengthW(hwnd)

                if length > 0 and class_name not in IGNORED_CLASSES and not user32.IsIconic(hwnd):
                    log.info(f"Forzo il focus sull'app sul desktop corrente: {class_name}")
                    user32.SetForegroundWindow(hwnd)
                    wx.CallLater(300, self._resetFlag)
                    return

            hwnd = user32.GetWindow(hwnd, 2)

        # PIANO B: nessuna app trovata, focus sul Desktop
        if desktop_hwnd:
            log.info("Nessuna app trovata sul desktop corrente. Focus sul Desktop principale.")
            user32.SetForegroundWindow(desktop_hwnd)

        wx.CallLater(300, self._resetFlag)

    def _resetFlag(self):
        self._is_resolving = False

    # --- SCORCIATOIA MANUALE DI EMERGENZA ---
    # Idea suggerita dalla community NVDA (issue #15868 sul loro repository
    # ufficiale): replica "Alt+Tab via e ritorno", il rimedio manuale che
    # gli utenti gia' usano quando il focus si blocca in casi che il
    # rilevamento automatico non intercetta.
    @scriptHandler.script(
        gesture="kb:nvda+control+f9",
        description="Forza il recupero del focus se bloccato su una finestra fantasma"
    )
    def script_forceFocusRecovery(self, gesture):
        try:
            fg = api.getForegroundObject()
            hwnd = getattr(fg, "windowHandle", 0)
        except Exception:
            hwnd = 0

        if hwnd:
            self._is_resolving = True
            self._fixGhostFocus(hwnd)
        else:
            log.info("Recupero manuale: nessun handle di finestra trovato per il foreground corrente.")
