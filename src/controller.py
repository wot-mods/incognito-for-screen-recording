class Controller(object):
    # Never raise in a listener of a client event: the client passes the error on.

    def __init__(self):
        self.events = []
        self.lobby_listener = None
        self.banner_shown = False
        self.cfg = self.defaults = None
        self.kept = set()
        self.masks = Masks(self.on_failed)
        self.warned = set()
        # The lobby is loaded, whatever page it shows.
        self.garage = False
        # By the key: until the game ends, the masks stay as they are.
        self.hidden = False
        self.key = None
        self.panel = Panel(self.moved, self.chosen)
        self.elsewhere = False
        self.route = None
        self.covered = False
        self.windows = None
        self.clicks = None

    def subscribe(self):
        self.defaults = load_config()
        self.cfg, self.kept = load_saved(dict(self.defaults))
        _configure_logging(self.cfg)
        # Before the first lobby: the client sets the name only once, when the lobby loads.
        self.masks.install(self.cfg)
        self.key = _key(self.cfg['toggleKey'], 'KEY_4')
        for event, listener in ((g_playerEvents.onAccountBecomeNonPlayer, self.leave_garage),
                                (InputHandler.g_instance.onKeyDown, self.key_down)):
            event += listener
            self.events.append((event, listener))

        # The lobby notification is optional and independent of the masks.
        try:
            from gui.shared import events, g_eventBus
            key = events.GUICommonEvent.LOBBY_VIEW_LOADED
            g_eventBus.addListener(key, self.on_lobby)
            self.lobby_listener = (g_eventBus, key)
        except Exception as exc:
            _warn(exc)
        self.guard_clicks()

    def guard_clicks(self):
        # The client hands a mouse button to its whole interface first (GUI.handleKeyEvent in
        # game.py) and has no place to register before that.
        self.unguard_clicks()
        try:
            client = GUI.handleKeyEvent

            def handle(event):
                try:
                    if event.isMouseButton() and self.panel.mouse(event):
                        return True
                except Exception as exc:
                    # The client's input must go on: the button goes to the client instead.
                    _once(('mouse', type(exc)), 'error', '%r' % (exc,))
                return client(event)

            GUI.handleKeyEvent = handle
            self.clicks = (handle, client)
        except Exception as exc:
            _warn(exc)

    def unguard_clicks(self):
        if self.clicks is not None:
            (handle, client), self.clicks = self.clicks, None
            try:
                # Another mod may have put its function in front since: that one stays.
                if GUI.handleKeyEvent is handle:
                    GUI.handleKeyEvent = client
            except Exception as exc:
                _warn(exc)

    def on_lobby(self, event):
        self.garage = True
        self.watch_route()
        self.watch_windows()
        self.show_banner(event)
        self.warn_failed()
        self.refresh()

    def watch_route(self):
        # The client starts its state machine anew with every lobby.
        self.unwatch_route()
        try:
            from gui.Scaleform.lobby_entry import getLobbyStateMachine
            machine = getLobbyStateMachine()
            machine.onVisibleRouteChanged += self.on_route
            self.route = machine.onVisibleRouteChanged
            self.on_route(machine.visibleRouteInfo)
        except Exception as exc:
            self.elsewhere = False
            _warn(exc)

    def unwatch_route(self):
        if self.route is not None:
            route, self.route = self.route, None
            try:
                route -= self.on_route
            except Exception as exc:
                _warn(exc)

    def on_route(self, info, *args):
        try:
            from gui.lobby_state_machine.states import isHangarState
            self.elsewhere = not isHangarState(info.state)
            _log('info', 'Lobby shows %r: display %s'
                 % (info.state, 'off' if self.elsewhere else 'on'))
            self.refresh()
        except Exception as exc:
            self.elsewhere = False
            _warn(exc)

    def watch_windows(self):
        self.unwatch_windows()
        try:
            from skeletons.gui.impl import IGuiLoader
            windows = dependency.instance(IGuiLoader).windowsManager
            windows.onWindowStatusChanged += self.on_window
            self.windows = windows
            self.on_window()
        except Exception as exc:
            self.covered = False
            _warn(exc)

    def unwatch_windows(self):
        if self.windows is not None:
            windows, self.windows = self.windows, None
            try:
                windows.onWindowStatusChanged -= self.on_window
            except Exception as exc:
                _warn(exc)

    def on_window(self, window_id=None, status=None, *args):
        try:
            from frameworks.wulf import WindowFlags, WindowLayer, WindowStatus
            # The client's own rule for a window above the garage (Hangar.py), without the layer of
            # windows that float beside the display, such as a chat.
            layers = (WindowLayer.TOP_SUB_VIEW, WindowLayer.FULLSCREEN_WINDOW,
                      WindowLayer.TOP_WINDOW, WindowLayer.OVERLAY)

            def covers(window):
                if (window.typeFlag in (WindowFlags.TOOLTIP, WindowFlags.CONTEXT_MENU)
                        or window.layer not in layers):
                    return False
                # The client reports a window while it is still being built, and asked for its
                # status then it fails: the reported window has the reported status.
                state = (status if window.uniqueID == window_id
                         else getattr(window, 'windowStatus', None))
                return state in (WindowStatus.LOADING, WindowStatus.LOADED)

            above = self.windows.findWindows(covers)
            names = '%r' % (above,)
        except Exception as exc:
            # Not asked again: the display then stands under the windows.
            self.unwatch_windows()
            above, names = [], 'unknown'
            _warn(exc)
        if bool(above) != self.covered:
            self.covered = bool(above)
            _log('info', 'Windows above the lobby: %s' % names)
            self.refresh()

    def key_down(self, event):
        # Passive listener. Always return None, even for a matching key.
        try:
            if (event.key != self.key or event.isRepeatedEvent()
                    or not _held(event, self.cfg['toggleModifier'])):
                return
            self.hidden = not self.hidden
            _log('info', 'Panel %s by key' % ('hidden' if self.hidden else 'shown'))
            self.refresh()
        except Exception as exc:
            _warn(exc)

    def leave_garage(self, *args):
        self.garage = False
        self.panel.hide()

    def show_banner(self, *args):
        if self.banner_shown:
            return
        try:
            from gui import SystemMessages
            message = ('<font size="16" color="#00b034">%s</font>'
                       '<font size="14" color="#F5DEB3"><tab><tab><b> ver. </b></font>'
                       '<font size="16" color="#00F5FF">%s</font>'
                       '<br><font size="15" color="#FFFF00">WG client up to %s</font>'
                       % (u'@MOD_NAME@', __version__, WG_CLIENT_SERIES))
            SystemMessages.pushMessage(message, SystemMessages.SM_TYPE.GameGreeting)
            self.banner_shown = True
            print('[incognito-for-screen-recording] greeting delivered: '
                  'incognito-for-screen-recording %s' % __version__)
        except Exception as exc:
            _warn(exc)

    def on_failed(self):
        self.warn_failed()
        self.refresh()

    def warn_failed(self):
        # A mod for privacy must not fail silently: a red message names each group once.
        new = self.masks.failed - self.warned
        if not new or not self.garage:
            return
        try:
            from gui import SystemMessages
            from gui.shared.notifications import NotificationPriorityLevel
            SystemMessages.pushMessage(failure_message(_lang(), new), SystemMessages.SM_TYPE.Error,
                                       NotificationPriorityLevel.MEDIUM)
            self.warned |= new
        except Exception as exc:
            _warn(exc)

    def close(self):
        if self.lobby_listener is not None:
            bus, key = self.lobby_listener
            self.lobby_listener = None
            try:
                bus.removeListener(key, self.on_lobby)
            except Exception as exc:
                _warn(exc)
        self.unwatch_route()
        self.unwatch_windows()
        self.unguard_clicks()
        self.leave_garage()
        self.masks.uninstall()
        while self.events:
            event, listener = self.events.pop()
            try:
                event -= listener
            except Exception as exc:
                _warn(exc)

    def refresh(self, *args):
        try:
            if not self.garage or self.hidden or self.elsewhere or self.covered:
                self.panel.hide()
            else:
                self.panel.show(garage_scene(_lang(), self.cfg, self.masks.failed),
                                self.cfg['garagePosition'], self.cfg['garageOffset'])
        except Exception as exc:
            _warn(exc)

    def use(self, cfg, key=None):
        self.cfg = self.masks.cfg = _validate_config(cfg)
        if key is not None:
            self.kept.add(key)
        save_saved(self.cfg, self.kept)

    def moved(self, place):
        self.use(dict(self.cfg, garagePosition=[round(place[0], 4), round(place[1], 4)]),
                 'garagePosition')
        _log('info', 'Panel moved: garagePosition %r' % (self.cfg['garagePosition'],))

    def chosen(self, key, value):
        key = str(key)
        if key == 'reset':
            self.kept = set()
            self.use(dict(self.defaults))
            self.masks.apply()
            self.panel.open = False
        elif key in GROUPS:
            # Scaleform may pass the values as text.
            self.use(dict(self.cfg, **{key: value in (True, 'true')}), key)
            self.masks.apply(key)
        elif key in ('theme', 'displayMode'):
            self.use(dict(self.cfg, **{key: str(value)}), key)
        elif key == 'transparency':
            self.use(dict(self.cfg, transparency=int(float(value))), key)
        else:
            raise ValueError(key)
        _log('info', 'Setting chosen: %s %r' % (key, value))
        self.refresh()
