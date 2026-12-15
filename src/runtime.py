import BigWorld
import GUI
import Keys
from PlayerEvents import g_playerEvents
from gui import InputHandler
from helpers import dependency, getClientLanguage, getShortClientVersion

__version__ = '@MOD_VERSION@'
WG_CLIENT_SERIES = '@WG_CLIENT_SERIES@'
_PREFIX = '[incognito-for-screen-recording]'


def _supported_client(version):
    pattern = r'^(?:v\.)?%s(?:\.\d+)?$' % re.escape(WG_CLIENT_SERIES)
    return bool(version and re.match(pattern, version.strip()))


_LEVELS = {'error': 0, 'info': 1}
_log_cfg = {'logLevel': 'error'}


def _configure_logging(cfg):
    _log_cfg['logLevel'] = cfg.get('logLevel', 'error')


def _log(level, msg):
    if _LEVELS[level] > _LEVELS.get(_log_cfg['logLevel'], 0):
        return
    print('%s[%s] %s' % (_PREFIX, level, msg))


def _warn(error):
    _log('error', '%r' % (error,))


def _lang():
    try:
        return 'de' if (getClientLanguage() or '').lower().startswith('de') else 'en'
    except Exception:
        return 'en'


def _key(name, fallback):
    code = getattr(Keys, name, None)
    if not isinstance(code, int) or code < 0:
        _warn('Unknown key %s, using %s' % (name, fallback))
        return getattr(Keys, fallback)
    return code


_notes = set()


def _once(key, level, msg):
    # tick() runs every 0.1 s: a lasting error must not fill the log.
    if key not in _notes:
        _notes.add(key)
        _log(level, msg)


# Below the client's gui/flash. swf.py builds it from card/Card.hx.
_SWF = 'incognito-for-screen-recording/card.swf'
# At interface scale 1: WIDTH and hexagon() in card/Card.hx.
_WIDTH = 340
_STRIP = 70
# In front of the client's garage (0.5, the wrapper's default), behind its bots menu (0.05).
_DEPTH = 0.08


def _interface_scale():
    try:
        from skeletons.account_helpers.settings_core import ISettingsCore
        scale = float(dependency.instance(ISettingsCore).interfaceScale.get() or 1.0)
    except Exception:
        return 1.0
    return scale if scale > 0 else 1.0


def _view():
    return tuple(GUI.screenResolution()[:2]) + (_interface_scale(),)


def _cursor():
    # The cursor comes in clip space: -1 to 1 from left to right and from bottom to top.
    x, y = GUI.mcursor().position
    return (x + 1) / 2.0, (1 - y) / 2.0


_MODIFIERS = {'ctrl': ('isCtrlDown', 'KEY_LCONTROL', 'KEY_RCONTROL'),
              'shift': ('isShiftDown', 'KEY_LSHIFT', 'KEY_RSHIFT'),
              'alt': ('isAltDown', 'KEY_LALT', 'KEY_RALT')}


def _held(event, modifier):
    if modifier is None:
        return True
    method, left, right = _MODIFIERS[modifier]
    return bool(getattr(event, method, lambda: False)() or BigWorld.isKeyDown(getattr(Keys, left))
                or BigWorld.isKeyDown(getattr(Keys, right)))


class Panel(object):
    def __init__(self, on_moved, on_set):
        self.on_moved, self.on_set = on_moved, on_set
        self.scene = self.flash = self.card = None
        self.payload = self.sent = None
        self.waiting = 0
        self.timer = self.grab = None
        self.wanted = self.place = (0.0, 0.0)
        # Pixels from the top middle of the screen, until the display is dragged.
        self.anchor = None
        self.spot = self.put = None
        self.view = None
        self.open = False
        self.page = 0
        self.caught = set()
        self.pressed = None

    def show(self, scene, place, offset):
        try:
            if self.grab is None:
                if place is None:
                    self.anchor = (offset[0], offset[1])
                else:
                    self.wanted, self.anchor = (place[0], place[1]), None
            self.scene = scene
            if self.flash is None:
                self.build()
            self.layout()
            if self.timer is None:
                self.timer = BigWorld.callback(0.1, self.tick)
                _once('shown', 'info', 'Panel shown')
        except Exception as exc:
            self.hide()
            _once(type(exc), 'error', '%r' % (exc,))

    def build(self):
        import SCALEFORM
        from gui.Scaleform.flash_wrapper import Flash, InputKeyMode
        flash = Flash(_SWF)
        try:
            component = flash.component
            # No input, like the client's crosshair: clicks come through mouse().
            component.wg_inputKeyMode = InputKeyMode.NO_HANDLE
            component.focus = component.moveFocus = False
            # Set before active(): the client orders its films when it adds them.
            component.position.z = _DEPTH
            flash.movie.backgroundAlpha = 0.0
            flash.movie.scaleMode = SCALEFORM.eMovieScaleMode.NO_SCALE
            flash.addExternalCallback('incognito.error', self.film_error)
            flash.addExternalCallback('incognito.view', self.viewed)
            flash.addExternalCallback('incognito.set', self.chosen)
            flash.active(True)
        except Exception as exc:
            try:
                flash.close()
            except Exception:
                pass  # The first error is the one to report.
            raise exc
        self.flash, self.card, self.sent, self.put, self.waiting = flash, None, None, None, 0
        # A new film shows the groups.
        self.page = 0

    def layout(self):
        self.view = _view()
        self.payload = self.data()
        self.fit()
        self.send()

    def data(self):
        return json.dumps(dict(self.scene, scale=self.view[2], open=self.open), sort_keys=True,
                          separators=(',', ':'))

    def fit(self):
        width, height, scale = self.view
        if self.anchor is not None and self.grab is None:
            self.wanted = (0.5 + self.anchor[0] * scale / float(width),
                           self.anchor[1] * scale / float(height))
        # Folded too: unfolding must not leave the screen.
        right = 1.0 - _WIDTH * scale / float(width)
        bottom = 1.0 - max(self.scene['heights']) * scale / float(height)
        self.place = (min(max(self.wanted[0], 0.0), max(right, 0.0)),
                      min(max(self.wanted[1], 0.0), max(bottom, 0.0)))
        self.spot = (int(self.place[0] * width + .5), int(self.place[1] * height + .5))

    def send(self):
        if self.payload == self.sent and self.spot == self.put:
            return
        if self.card is None:
            # card/Root.hx declares this field.
            self.card = getattr(getattr(self.flash.movie, 'root', None), 'card', None) or None
            if self.card is None:
                return  # Not ready yet: tick() tries again.
            _once('ready', 'info', 'Card film ready')
        if self.spot != self.put:
            self.card.moveTo(self.spot[0], self.spot[1])
            self.put = self.spot
        if self.payload != self.sent:
            self.card.setData(self.payload)
            self.sent = self.payload

    def film_error(self, *args):
        _once('film %r' % (args,), 'error', 'Card film: %r' % (args,))

    def viewed(self, shown, page, *args):
        # The film is in this state already: it gets it again only with other news or as a new
        # film. Scaleform may pass the values as text.
        current = self.payload == self.sent
        self.open, self.page = shown in (True, 'true'), int(float(page))
        self.payload = self.data()
        if current:
            self.sent = self.payload

    def size(self):
        if self.open:
            return _WIDTH, self.scene['heights'][self.page]
        return self.scene['strip'], _STRIP

    def chosen(self, *args):
        try:
            self.on_set(*args)
        except Exception as exc:
            _once(type(exc), 'error', '%r' % (exc,))

    def hit(self, x, y):
        width, height, scale = self.view
        left, top = self.spot[0] / float(width), self.spot[1] / float(height)
        shown = self.size()
        return (left <= x <= left + shown[0] * scale / width
                and top <= y <= top + shown[1] * scale / height)

    def pointing(self):
        cursor = GUI.mcursor()
        return bool(cursor.visible and cursor.active)

    def covers(self, x, y):
        return self.card is not None and self.pointing() and self.hit(x, y)

    def mouse(self, event):
        # True keeps the event from the client: a press on the display and the release that
        # follows it, wherever that comes.
        key = event.key
        if event.isRepeatedEvent():
            return key in self.caught
        x, y = _cursor()
        if event.isKeyDown():
            self.caught.discard(key)
            if not self.covers(x, y):
                return False
            self.caught.add(key)
            if key == Keys.KEY_LEFTMOUSE:
                self.pressed = self.spot
                if _held(event, 'ctrl'):
                    self.grab = (self.place[0] - x, self.place[1] - y, self.spot, self.wanted)
                    self.follow()
            return True
        if key not in self.caught:
            return False
        self.caught.discard(key)
        if key == Keys.KEY_LEFTMOUSE:
            grab, self.grab = self.grab, None
            if grab is not None:
                # Where the cursor let go, not where the last frame saw it. A dragged display
                # no longer follows the anchor.
                anchor, self.anchor = self.anchor, None
                self.wanted = (x + grab[0], y + grab[1])
                self.fit()
                self.send()
                if self.spot != grab[2]:
                    self.on_moved(self.place)
                    return True
                # A Ctrl click that left the display on its pixel is no new place.
                self.wanted, self.anchor = grab[3], anchor
            if self.pressed == self.spot and self.covers(x, y):
                width, height, scale = self.view
                self.card.click((x * width - self.spot[0]) / scale,
                                (y * height - self.spot[1]) / scale)
        return True

    def follow(self):
        if self.timer is not None:
            BigWorld.cancelCallback(self.timer)
            self.timer = BigWorld.callback(0.0, self.tick)

    def tick(self):
        self.timer = None
        try:
            if self.grab is not None:
                x, y = _cursor()
                self.wanted = (x + self.grab[0], y + self.grab[1])
            if _view() != self.view:
                self.layout()
            else:
                self.fit()
                self.send()
            if self.card is None and self.grab is None:
                # 30 ticks of 0.1 s. A drag ticks every frame and does not count.
                self.waiting += 1
                if self.waiting == 30:
                    _once('waiting', 'error', 'Card film not ready: no root.card in gui/flash/'
                          + _SWF)
        except Exception as exc:
            self.grab = None
            _once(type(exc), 'error', '%r' % (exc,))
        if self.flash is not None:
            self.timer = BigWorld.callback(0.0 if self.grab is not None else 0.1, self.tick)

    def hide(self):
        if self.timer is not None:
            try:
                BigWorld.cancelCallback(self.timer)
            except Exception as exc:
                _warn(exc)
            self.timer = None
        self.grab = None
        flash, self.flash, self.card, self.sent = self.flash, None, None, None
        if flash is not None:
            try:
                flash.close()
            except Exception as exc:
                _warn(exc)
