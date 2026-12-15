import weakref

_MODELS = 'gui.impl.gen.view_models.'
_CLAN_CHANNEL = u'Clan'
_NAMES = ('hideUserInfo', 'hideBattleNames')
_CLANS = ('hideClanInfo', 'hideBattleNames')
_PEOPLE = ('hideUserInfo', 'hideClanInfo', 'hideBattleNames')
_TAG = re.compile(r' ?\[([^\]]*)\]')
# A chat channel keeps up to 100 lines: room for ten of them.
_LINES = 1000


class Players(object):
    # The names stay in memory only.

    def __init__(self):
        self.battle = None
        self.seen = 0
        self.count = 0
        # 0 is the own player, -1 a bot: that one has no account behind its name.
        self.vehicles = {}
        self.names = {}
        self.real = {}
        self.clan = None
        # The lobby's windows keep their rows, so its numbers last until the game ends.
        self.listed = {}
        self.listed_count = 0
        self.back = {}
        self.ids = {}

    def learn(self):
        player = BigWorld.player()
        arena = getattr(player, 'arena', None)
        if arena is None:
            return
        vehicles = arena.vehicles
        if arena.arenaUniqueID != self.battle:
            # The table of the last battle stays until here: its results come in the lobby.
            self.battle, self.seen, self.count = arena.arenaUniqueID, 0, 0
            self.vehicles, self.names, self.real = {}, {}, {}
        if len(vehicles) == self.seen:
            return
        self.seen = len(vehicles)
        own = getattr(player, 'playerVehicleID', None)
        # By vehicle id: a player keeps the number in every display of the battle.
        for vehicle in sorted(vehicles):
            if vehicle in self.vehicles:
                continue
            info = vehicles[vehicle]
            if vehicle == own:
                number = 0
                self.clan = info.get('clanAbbrev') or self.clan
            elif not info.get('avatarSessionID'):
                number = -1
            else:
                self.count += 1
                number = self.count
            self.vehicles[vehicle] = number
            for key in ('name', 'fakeName'):
                if info.get(key):
                    self.names.setdefault(info[key], number)

    def label(self, cfg, number):
        if number:
            return u'%s %d' % (cfg['placeholderName'], number)
        return cfg['placeholderName']

    def shown(self, cfg, number, value):
        text = self.label(cfg, number)
        # The results' tooltips search a player by the name the page shows.
        self.real.setdefault(text, value)
        return text

    def lobby(self, cfg, value, dbID=None):
        if not value:
            return value
        number = self.listed.get(value)
        if number is None:
            if value == getattr(BigWorld.player(), 'name', None):
                number = 0
            elif not cfg.get('hideBattleNames'):
                return value
            else:
                self.listed_count += 1
                number = self.listed_count
            self.listed[value] = number
        if not self.hidden(cfg, number):
            return value
        text = self.label(cfg, number)
        # A context menu gets the name its window shows, the client acts on the one behind it.
        self.back[text] = value
        if dbID:
            self.ids[text] = dbID
        return text

    def behind(self, text, dbID=None):
        # The table's keys are text, a window may hand back bytes.
        shown = text.decode('utf-8') if isinstance(text, bytes) else text
        real = self.back.get(shown)
        # With an id only that player's: the results' placeholders may look the same.
        if real is None or dbID is not None and self.ids.get(shown) != dbID:
            return text
        return real

    def hidden(self, cfg, number):
        if number is None or number < 0:
            return False
        return bool(cfg.get('hideBattleNames') or (number == 0 and cfg.get('hideUserInfo')))

    def number(self, cfg, value):
        number = self.names.get(value)
        if number is None and value == getattr(BigWorld.player(), 'name', None):
            number = self.names[value] = 0
        if number is None and cfg.get('hideBattleNames'):
            # A player of older results: the numbers go on.
            self.count += 1
            number = self.names[value] = self.count
        return number

    def vehicle(self, cfg, vehicle, value, passed=None):
        self.learn()
        number = self.vehicles.get(vehicle)
        if number is None and passed:
            # A chat line of someone the arena does not list brings the name alone.
            number, value = self.number(cfg, passed), passed
        return self.shown(cfg, number, value) if self.hidden(cfg, number) else None

    def name(self, cfg, value):
        if not value:
            return value
        self.learn()
        number = self.number(cfg, value)
        return self.shown(cfg, number, value) if self.hidden(cfg, number) else value

    def clan_tag(self, cfg, value):
        if not value:
            return value
        if cfg.get('hideBattleNames'):
            return ''
        self.learn()
        # The tag of a clan mate gives the own clan away.
        return '' if cfg.get('hideClanInfo') and value == self.clan else value

    def untagged(self, cfg, text):
        return _TAG.sub(lambda tag: tag.group() if self.clan_tag(cfg, tag.group(1)) else u'', text)


class _Instead(object):
    # A client object with some values replaced: the object itself stays as it is.

    def __init__(self, inner, **values):
        self.__dict__.update(values, _inner=inner)

    def __getattr__(self, key):
        return getattr(self._inner, key)

    def getArgument(self, key, *default):
        if key in self.__dict__:
            return self.__dict__[key]
        return self._inner.getArgument(key, *default)


_players = Players()


def _placeholder(cfg, value):
    return cfg['placeholderName']


def _own_clan(cfg, value):
    _players.clan = value or _players.clan
    return ''


def _channel(cfg, value):
    # Gets the name of every chat channel. The client names the clan's "[<tag>]"
    # (XmppClanChannelEntity in messenger/proto/xmpp/entities.py).
    if value and value[:1] == '[' and value[-1:] == ']':
        return _CLAN_CHANNEL
    return value


# Module below _MODELS, class, setter, groups, and what the page gets instead while one of the
# groups is hidden: a value, or a function of the config and the real value.
MASKS = (
    ('views.lobby.page.header.user_info_model', 'UserInfoModel', 'setUserName',
     ('hideUserInfo',), _placeholder),
    ('views.lobby.page.header.user_info_model', 'UserInfoModel', 'setEmail', ('hideUserInfo',),
     ''),
    ('views.lobby.page.header.premium_account_subscription_model',
     'PremiumAccountSubscriptionModel', 'setExpiryTime', ('hideUserInfo',), 0),
    ('views.lobby.page.footer.contacts_list_model', 'ContactsListModel', 'setContactsCount',
     ('hideUserInfo',), 0),
    ('views.lobby.page.footer.session_stats_model', 'SessionStatsModel', 'setBattleCount',
     ('hideUserInfo',), 0),
    # An empty tag alone would show as "[]".
    ('views.lobby.page.header.user_info_model', 'UserInfoModel', 'setIsInClan',
     ('hideClanInfo',), False),
    ('views.lobby.page.header.user_info_model', 'UserInfoModel', 'setClanAbbrev',
     ('hideClanInfo',), _own_clan),
    ('views.lobby.hangar.main_menu_model', 'MainMenuModel', 'setClanEmblem', ('hideClanInfo',),
     ''),
    ('views.lobby.page.footer.message_model', 'MessageModel', 'setName', ('hideClanInfo',),
     _channel),
    # Any status but AVAILABLE draws two dashes and drops the tooltip with the real amount.
    ('views.lobby.page.header.currency_model', 'CurrencyModel', 'setStatus', ('hideCurrencies',),
     'NOT_AVAILABLE'),
    ('views.lobby.page.header.currency_model', 'CurrencyModel', 'setValue', ('hideCurrencies',),
     0),
    ('views.lobby.personal_reserves.reserves_entry_point_model', 'ReservesEntryPointModel',
     'setTotalReserves', ('hideCurrencies',), 0),
    ('views.lobby.page.footer.server_info_model', 'ServerInfoModel', 'setServerName',
     ('hideServerInfo',), ''),
    ('common.user_name_model', 'UserNameModel', 'setUserName', _NAMES, _players.name),
    ('common.user_name_model', 'UserNameModel', 'setHiddenUserName', _NAMES, _players.name),
    ('common.user_name_model', 'UserNameModel', 'setClanAbbrev', _CLANS, _players.clan_tag),
    ('common.account_model', 'AccountModel', 'setUserName', _NAMES, _players.name),
    ('common.account_model', 'AccountModel', 'setFakeUserName', _NAMES, _players.name),
    ('common.account_model', 'AccountModel', 'setClanAbbrev', _CLANS, _players.clan_tag),
    ('views.lobby.battle_results.detailed_personal_efficiency_model',
     'DetailedPersonalEfficiencyModel', 'setUserName', _NAMES, _players.name),
    ('views.lobby.platoon.common_player_data_model', 'CommonPlayerDataModel', 'setName', _NAMES,
     _players.lobby),
    ('views.lobby.platoon.common_player_data_model', 'CommonPlayerDataModel', 'setClanTag', _CLANS,
     _players.clan_tag),
)
_FORMAT = 'gui.battle_control.arena_info.'
_TOOLTIPS = 'gui.impl.lobby.tooltips.battle_efficiency_tooltips_views'
_CONTACTS = 'messenger.gui.Scaleform.data.contacts_vo_converter'
_PLATOON = 'gui.impl.lobby.platoon.view.'


class Masks(object):
    # The replaced functions run inside the client's own code: never raise there, and never log
    # a value.

    def __init__(self, on_failed):
        self.on_failed = on_failed
        self.cfg = {}
        self.placed = []
        self.patched = []
        self.failed = set()
        self.lines = {}
        self.order = []

    def install(self, cfg):
        self.cfg = cfg
        for module, name, setter, groups, mask in MASKS:
            try:
                owner = getattr(__import__(_MODELS + module, fromlist=[name]), name)
                client = owner.__dict__[setter]
                # The models have slots and no __dict__: the real value is kept beside them.
                real = weakref.WeakKeyDictionary()
                ours = self.wrap(client, groups, mask, real)
                setattr(owner, setter, ours)
                self.placed.append((owner, setter, ours, client, groups, mask, real))
            except Exception as exc:
                self.fail(groups, '%s.%s' % (name, setter), exc)
        # Module, class (None for a function of the module), attribute, groups, and what makes
        # ours from the client's.
        for module, name, attribute, groups, make in (
                # One function gives every Flash display of the battle and its chat the name.
                (_FORMAT + 'player_format', 'PlayerFullNameFormatter', 'format', _NAMES,
                 self.formatter),
                # Lists, markers and the formatter read the tag from this slot.
                (_FORMAT + 'arena_vos', 'PlayerInfoVO', 'clanAbbrev', _CLANS, self.clan_slot),
                ('dog_tags_common.player_dog_tag', 'DisplayableDogTag', 'getNickName', _NAMES,
                 self.reader(_NAMES, _players.name)),
                ('dog_tags_common.player_dog_tag', 'DisplayableDogTag', 'getClanTag', _CLANS,
                 self.reader(_CLANS, _players.clan_tag)),
                (_TOOLTIPS, 'BattleResultsStatsTooltipView', '__init__', (), self.lookup),
                (_TOOLTIPS, 'BattleResultsCriticalDamageTooltipView', '__init__', (),
                 self.lookup),
                # Most names of the lobby: chat lines, channel members, invites, platoon.
                ('gui.lobby_context', 'LobbyContext', 'getPlayerFullName', _PEOPLE,
                 self.full_name),
                # Contacts, their search and the window for platoon invites.
                (_CONTACTS, 'ContactConverter', 'makeBaseUserProps', _PEOPLE, self.contact),
                (_CONTACTS, None, 'makeClanFullName', _CLANS, self.clan_group),
                ('gui.shared.tooltips.common', 'ContactTooltipData',
                 '_ContactTooltipData__makeUnitStr', _CLANS, self.unit),
                ('messenger.proto.xmpp.entities', '_XMPPChannelEntity', 'getFullName', _NAMES,
                 self.channel),
                # Not getFullName: the footer's setter would keep "Clan" as the real name.
                ('messenger.gui.Scaleform.meta.ChannelWindowMeta', 'ChannelWindowMeta',
                 'as_setTitleS', ('hideClanInfo',), self.title),
                ('messenger.gui.Scaleform.channels.layout', 'LobbyLayout', 'addMessage', _PEOPLE,
                 self.stored_line),
                ('messenger.gui.Scaleform.channels.layout', 'LobbyLayout', 'getHistory', _PEOPLE,
                 self.history),
                ('gui.Scaleform.daapi.view.lobby.user_cm_handlers', 'BaseUserCMHandler',
                 '_initFlashValues', (), self.menu),
                (_PLATOON + 'platoon_members_view', 'SquadMembersView', 'createContextMenu', (),
                 self.member_menu),
                # Not addMessageToView: an opened chat fills itself from the channel past it.
                (_PLATOON + 'subview.platoon_chat_subview', 'ChatSubview',
                 '_ChatSubview__addMessage', _NAMES, self.chat_line)):
            try:
                owner = __import__(module, fromlist=[name or ''])
                if name:
                    owner = getattr(owner, name)
                client = owner.__dict__[attribute]
                ours = make(client)
                setattr(owner, attribute, ours)
                self.patched.append((owner, attribute, ours, client))
            except Exception as exc:
                self.fail(groups, '.'.join(filter(None, (name, attribute))), exc)

    def wrap(self, client, groups, mask, real):
        def setter(model, value):
            shown = value
            try:
                shown = self.masked(groups, mask, value)
                real[model] = value
            except Exception as exc:
                self.fail(groups, client.__name__, exc)
            return client(model, shown)
        return setter

    def formatter(self, client):
        # The client passes playerName by keyword: the names of the parameters are its own.
        def format(formatter, vInfoVO, playerName=None, *args, **kwargs):
            shown = None
            try:
                shown = _players.vehicle(self.cfg, vInfoVO.vehicleID, vInfoVO.player.name,
                                         playerName)
            except Exception as exc:
                self.fail(_NAMES, 'format', exc)
            # Also over the name a chat message brings along.
            result = client(formatter, vInfoVO, playerName if shown is None else shown, *args,
                            **kwargs)
            if shown is not None:
                try:
                    result = result._replace(playerFakeName=shown)
                except Exception as exc:
                    self.fail(_NAMES, 'format', exc)
            return result
        return format

    def clan_slot(self, client):
        def get(player):
            value = client.__get__(player, type(player))
            try:
                return _players.clan_tag(self.cfg, value)
            except Exception as exc:
                self.fail(_CLANS, 'clanAbbrev', exc)
                return value
        return property(get, client.__set__)

    def reader(self, groups, mask):
        def make(client):
            def read(owner, *args, **kwargs):
                value = client(owner, *args, **kwargs)
                try:
                    return self.masked(groups, mask, value)
                except Exception as exc:
                    self.fail(groups, client.__name__, exc)
                    return value
            return read
        return make

    def lookup(self, client):
        # The page hands back the name it shows, and the client searches its results by it.
        def __init__(view, arenaUniqueID, paramType, userName=None, *args, **kwargs):
            try:
                # The table's keys are text, the page may hand back bytes.
                shown = userName.decode('utf-8') if isinstance(userName, bytes) else userName
                userName = _players.real.get(shown, userName)
            except Exception as exc:
                self.fail((), '__init__', exc)
            return client(view, arenaUniqueID, paramType, userName, *args, **kwargs)
        return __init__

    def full_name(self, client):
        def getPlayerFullName(context, pName, clanInfo=None, clanAbbrev=None, *args, **kwargs):
            try:
                if clanInfo and len(clanInfo) > 1:
                    clanAbbrev, clanInfo = clanInfo[1], None
                dbID = kwargs.get('pDBID', args[1] if len(args) > 1 else None)
                pName = _players.lobby(self.cfg, pName, dbID)
                clanAbbrev = _players.clan_tag(self.cfg, clanAbbrev)
            except Exception as exc:
                self.fail(_PEOPLE, 'getPlayerFullName', exc)
            return client(context, pName, clanInfo, clanAbbrev, *args, **kwargs)
        return getPlayerFullName

    def contact(self, client):
        method = client.__func__

        def makeBaseUserProps(cls, contact, *args, **kwargs):
            props = method(cls, contact, *args, **kwargs)
            try:
                props = dict(props, userName=_players.lobby(self.cfg, props.get('userName'),
                                                            contact.getID()),
                             clanAbbrev=_players.clan_tag(self.cfg, props.get('clanAbbrev')))
            except Exception as exc:
                self.fail(_PEOPLE, 'makeBaseUserProps', exc)
            return props
        return classmethod(makeBaseUserProps)

    def clan_group(self, client):
        def makeClanFullName(clanAbbrev, *args, **kwargs):
            text = client(clanAbbrev, *args, **kwargs)
            try:
                return _players.untagged(self.cfg, text)
            except Exception as exc:
                self.fail(_CLANS, 'makeClanFullName', exc)
                return text
        return makeClanFullName

    def unit(self, client):
        def makeUnitStr(tooltip, descr, val, *args, **kwargs):
            try:
                if isinstance(val, (type(u''), type(''))):
                    shown = _players.untagged(self.cfg, val)
                    # The clan's line holds only the tag: without it the line goes.
                    if val.strip() and not shown.strip():
                        return u''
                    val = shown
            except Exception as exc:
                self.fail(_CLANS, 'makeUnitStr', exc)
            return client(tooltip, descr, val, *args, **kwargs)
        return makeUnitStr

    def channel(self, client):
        def getFullName(entity, *args, **kwargs):
            name = client(entity, *args, **kwargs)
            try:
                # A private channel is named after the other player.
                if entity.isPrivate():
                    return _players.lobby(self.cfg, name)
            except Exception as exc:
                self.fail(_NAMES, 'getFullName', exc)
            return name
        return getFullName

    def title(self, client):
        def as_setTitleS(window, title, *args, **kwargs):
            try:
                title = self.masked(('hideClanInfo',), _channel, title)
            except Exception as exc:
                self.fail(('hideClanInfo',), 'as_setTitleS', exc)
            return client(window, title, *args, **kwargs)
        return as_setTitleS

    def stored_line(self, client):
        # The channel keeps a line as finished text: the message behind it is kept here.
        def addMessage(layout, message, doFormatting=True, *args, **kwargs):
            result = client(layout, message, doFormatting, *args, **kwargs)
            try:
                lines = layout._channel.getHistory()
                if lines:
                    self.lines[id(lines[-1])] = (lines[-1], message, doFormatting)
                    self.order.append(id(lines[-1]))
                if len(self.order) > _LINES:
                    self.lines.pop(self.order.pop(0), None)
            except Exception as exc:
                self.fail(_PEOPLE, 'addMessage', exc)
            return result
        return addMessage

    def history(self, client):
        # A window opened later shows the names by the current boxes, not by those of its arrival.
        def getHistory(layout, *args, **kwargs):
            lines = client(layout, *args, **kwargs)
            try:
                return [self.again(layout, line) for line in lines]
            except Exception as exc:
                self.fail(_PEOPLE, 'getHistory', exc)
                return lines
        return getHistory

    def again(self, layout, line):
        known = self.lines.get(id(line))
        if known is None or known[0] is not line:
            return line
        return layout._format(known[1], known[2])

    def menu(self, client):
        def _initFlashValues(handler, ctx, *args, **kwargs):
            result = client(handler, ctx, *args, **kwargs)
            try:
                handler.userName = _players.behind(handler.userName, handler.databaseID)
            except Exception as exc:
                self.fail((), '_initFlashValues', exc)
            return result
        return _initFlashValues

    def member_menu(self, client):
        # The page hands back the name it shows, and the client searches its slots by it.
        def createContextMenu(view, event, *args, **kwargs):
            try:
                shown = event.getArgument('userName')
                real = _players.behind(shown)
                if real != shown:
                    event = _Instead(event, userName=real)
            except Exception as exc:
                self.fail((), 'createContextMenu', exc)
            return client(view, event, *args, **kwargs)
        return createContextMenu

    def chat_line(self, client):
        def addMessage(view, message, *args, **kwargs):
            try:
                name = _players.lobby(self.cfg, message.accountName)
                if name != message.accountName:
                    message = _Instead(message, accountName=name)
            except Exception as exc:
                self.fail(_NAMES, '__addMessage', exc)
            return client(view, message, *args, **kwargs)
        return addMessage

    def masked(self, groups, mask, value):
        if not any(self.cfg.get(group) for group in groups):
            return value
        return mask(self.cfg, value) if callable(mask) else mask

    def fail(self, groups, place, exc):
        # The error's type only: its text may quote the real value.
        _once(('mask', groups, place), 'error', 'Mask %s of %s failed: %s'
              % (place, ', '.join(groups) or 'no group', type(exc).__name__))
        new = set(groups) - self.failed
        if new:
            self.failed |= new
            try:
                self.on_failed()
            except Exception as error:
                _once(('failed', type(error)), 'error', type(error).__name__)

    def apply(self, only=None):
        for owner, setter, ours, client, groups, mask, real in self.placed:
            if only is not None and only not in groups:
                continue
            for model, value in list(real.items()):
                # A model whose view is gone has lost its proxy.
                if getattr(model, 'proxy', None) is None:
                    continue
                try:
                    client(model, self.masked(groups, mask, value))
                except Exception as exc:
                    self.fail(groups, setter, exc)

    def uninstall(self):
        self.cfg = {}
        self.lines.clear()
        del self.order[:]
        self.apply()
        for placed in (self.placed, self.patched):
            while placed:
                owner, name, ours, client = placed.pop()[:4]
                try:
                    # Another mod may have wrapped the function since: that one stays, and ours
                    # passes every value on without a config.
                    if owner.__dict__.get(name) is ours:
                        setattr(owner, name, client)
                except Exception as exc:
                    _warn(exc)
