_TEXTS = {
    'en': {
        'pill': u'{0} / {1} ACTIVE', 'active': u'ACTIVE', 'short': u'NOT ACTIVE', 'hide': u'HIDE',
        'names': (u'User info', u'Clan info', u'Credits', u'Server info', u'All players'),
        'details': (u'Premium days, friends, battles', u'Clan tag, emblem, clan chat',
                    u'Bonds, gold, credits, free XP', u'Server name',
                    u'Names and clans of other players'),
        'failed': u'Protection not active', 'warnTitle': u'PROTECTION NOT ACTIVE',
        'warn': u'{0}: the client has changed. Visible right now.',
        'message': u'Incognito: protection not active for {0}. The client has changed.',
        'note': (u'Replaces only what is shown. Account, chat', u'and platoon keep working as before.'),
        'transparency': u'TRANSPARENCY', 'pct': u'{0}%', 'design': u'THEME', 'modern': u'MODERN',
        'classic': u'CLASSIC', 'view': u'DISPLAY', 'compact': u'COMPACT', 'expanded': u'EXPANDED',
        'reset': u'RESET ALL', 'resetAsk': u'RESET ALL?', 'yes': u'YES', 'no': u'NO',
        'ctrl': u'Ctrl', 'shift': u'Shift', 'alt': u'Alt',
        # "||" splits the blocks, "|" their lines: the heading, then lines that fit 280 px.
        'help': (u'MOVE|Hold Ctrl and drag the display with|the left mouse button.||'
                 u'HIDE|Each checked group shows a placeholder|instead of the real value.||'
                 u'YOUR NAME|Your own name always stays visible.|Mods are not allowed to hide it.||'
                 u'HIDE THE DISPLAY|{0} hides the display and shows|it again. Hidden groups stay hidden.||'
                 u'LIMITS|Shop and clan portal are web pages|in the game. The mod cannot reach them.'),
    },
    'de': {
        'pill': u'{0} / {1} AKTIV', 'active': u'AKTIV', 'short': u'NICHT AKTIV', 'hide': u'VERBERGEN',
        'names': (u'User Infos', u'Clan Infos', u'Credits', u'Server Infos', u'Alle Spieler'),
        'details': (u'Premium-Tage, Freunde, Gefechte', u'Clan-Tag, Emblem, Clan-Chat',
                    u'Anleihen, Gold, Kreditpunkte, Freie EP', u'Name des Servers',
                    u'Namen und Clans anderer Spieler'),
        'failed': u'Schutz nicht aktiv', 'warnTitle': u'SCHUTZ NICHT AKTIV',
        'warn': u'{0}: Der Client hat sich geändert. Gerade sichtbar.',
        'message': u'Incognito: Schutz nicht aktiv für {0}. Der Client hat sich geändert.',
        'note': (u'Ersetzt nur die Anzeige. Konto, Chat und Zug', u'laufen unverändert weiter.'),
        'transparency': u'TRANSPARENZ', 'pct': u'{0} %', 'design': u'DESIGN', 'modern': u'MODERN',
        'classic': u'KLASSIK', 'view': u'ANZEIGE', 'compact': u'KOMPAKT', 'expanded': u'ERWEITERT',
        'reset': u'ALLES ZURÜCKSETZEN', 'resetAsk': u'ALLES ZURÜCKSETZEN?', 'yes': u'JA',
        'no': u'NEIN', 'ctrl': u'Strg', 'shift': u'Umschalt', 'alt': u'Alt',
        'help': (u'VERSCHIEBEN|Strg-Taste halten und die Anzeige|mit der linken Maustaste ziehen.||'
                 u'VERBERGEN|Jede Gruppe mit Haken zeigt einen|Platzhalter statt des echten Werts.||'
                 u'DEIN NAME|Dein eigener Name bleibt immer sichtbar.|Mods dürfen ihn nicht verbergen.||'
                 u'ANZEIGE AUSBLENDEN|{0} blendet die Anzeige aus|und wieder ein. Was verborgen ist,|bleibt verborgen.||'
                 u'GRENZEN|Shop und Clan-Portal sind Webseiten|im Spiel. Der Mod erreicht sie nicht.'),
    },
}
# Exactly the characters card/Card.hx embeds.
_FONT_RANGES = ((0x20, 0x7e), (0xa0, 0x148), (0x14a, 0x17f), (0x400, 0x45f), (0x2013, 0x2014),
                (0x2018, 0x2019), (0x201c, 0x201d), (0x2026, 0x2026), (0x20ac, 0x20ac))
# click() in card/Card.hx counts on steps of 10; config.py allows up to the last one.
CLEAR_STEPS = (0, 10, 20, 30, 40, 50, 60, 70)
# What fits the 288 px of the warning at 12 px.
_LINE = 42
# HANDLE in card/Card.hx.
_HANDLE = 34


def _wrap(text, width=_LINE):
    lines = []
    for word in text.split(u' '):
        if lines and len(lines[-1]) + 1 + len(word) <= width:
            lines[-1] += u' ' + word
        else:
            lines.append(word)
    return lines


def _layout(data):
    # The measures of card/Card.hx: the film cannot report them in time, and the mod needs them
    # to keep clicks from the client.
    warn = data['warn']
    strip = 64 if data['displayMode'] == 'compact' else 300 if warn else 238
    values = (72 + 50 * len(data['groups']) + (38 + 16 * len(warn) if warn else 0)
              + 16 * len(data['note']))
    y, bottom = 74, 50
    for block in data['help']:
        bottom = y + 3 + 17 * (len(block) - 1) + 12
        y += 17 * len(block) + 14
    return strip, [values + _HANDLE, 256 + _HANDLE, bottom + _HANDLE]


def _toggle(texts, cfg):
    key = cfg['toggleKey'][len('KEY_'):]
    modifier = cfg['toggleModifier']
    return key if modifier is None else texts[modifier] + u'+' + key


def _failed_names(texts, failed):
    return u', '.join(name for group, name in zip(GROUPS, texts['names']) if group in failed)


def failure_message(lang, failed):
    texts = _TEXTS[lang]
    return texts['message'].format(_failed_names(texts, failed))


def garage_scene(lang, cfg, failed):
    texts = _TEXTS[lang]
    active = sum(1 for group in GROUPS if cfg[group] and group not in failed)
    data = {
        'title': u'Incognito', 'pill': texts['pill'].format(active, len(GROUPS)),
        'active': active, 'count': u'%d / %d' % (active, len(GROUPS)),
        'activeLabel': texts['active'], 'short': texts['short'],
        'hideLabel': texts['hide'],
        'groups': [[group, name.upper(), texts['failed'] if group in failed else detail,
                    bool(cfg[group]), group in failed]
                   for group, name, detail in zip(GROUPS, texts['names'], texts['details'])],
        'badge': ([u'!', 'red'] if failed else [u'', 'green'] if active == len(GROUPS)
                  else [u'%d' % active, 'gold'] if active else None),
        'warnTitle': texts['warnTitle'],
        'warn': _wrap(texts['warn'].format(_failed_names(texts, failed))) if failed else [],
        'note': list(texts['note']),
        'clearLabel': texts['transparency'], 'steps': [texts['pct'].format(s) for s in CLEAR_STEPS],
        'designLabel': texts['design'], 'themes': [texts['modern'], texts['classic']],
        'viewLabel': texts['view'], 'views': [texts['compact'], texts['expanded']],
        'reset': texts['reset'], 'resetAsk': texts['resetAsk'], 'yes': texts['yes'],
        'no': texts['no'],
        'help': [block.split(u'|')
                 for block in texts['help'].format(_toggle(texts, cfg)).split(u'||')],
        'displayMode': cfg['displayMode'], 'theme': cfg['theme'],
        'transparency': cfg['transparency'],
    }
    data['strip'], data['heights'] = _layout(data)
    return data
