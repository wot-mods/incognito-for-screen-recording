# -*- coding: utf-8 -*-
DEFAULT_JSON = b'{"hideUserInfo": false, "hideClanInfo": false, "hideCurrencies": false, "hideServerInfo": false, "hideBattleNames": false, "placeholderName": "Player", "garageOffset": [-387, 38], "garagePosition": null, "displayMode": "compact", "theme": "classic", "transparency": 0, "toggleKey": "KEY_4", "toggleModifier": "ctrl", "logLevel": "error"}'
import json
import os
import re

GROUPS = ('hideUserInfo', 'hideClanInfo', 'hideCurrencies', 'hideServerInfo', 'hideBattleNames')


def _parse_config(raw):
    if isinstance(raw, bytes):
        raw = raw.decode('utf-8-sig')
    # Match quoted strings first so an embedded // or escaped quote survives.
    raw = re.sub(r'"(?:[^"\\]|\\.)*"|//[^\r\n]*',
                 lambda m: '' if m.group().startswith('//') else m.group(), raw)
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError('expected a JSON object')
    return data


def _validate_config(data):
    # build.py execs this function in isolation via AST: it may use only builtins, json and re.
    for name in ('hideUserInfo', 'hideClanInfo', 'hideCurrencies', 'hideServerInfo',
                 'hideBattleNames'):
        if type(data[name]) is not bool:
            raise ValueError(name)
    name = data['placeholderName']
    if not isinstance(name, type(u'')) or not 1 <= len(name) <= 24 or name != name.strip():
        raise ValueError('placeholderName')

    def pair(value, low, high):
        return (isinstance(value, list) and len(value) == 2
                and all(type(v) in (int, float) and low <= v <= high for v in value))
    if not pair(data['garageOffset'], -8000, 8000):
        raise ValueError('garageOffset')
    if data['garagePosition'] is not None and not pair(data['garagePosition'], 0, 1):
        raise ValueError('garagePosition')
    if data['displayMode'] not in ('compact', 'expanded'):
        raise ValueError('displayMode')
    if data['theme'] not in ('modern', 'classic'):
        raise ValueError('theme')
    clear = data['transparency']
    if type(clear) not in (int, float) or not 0 <= clear <= 70:
        raise ValueError('transparency')
    key = data['toggleKey']
    if not isinstance(key, type(u'')) or not re.match(r'KEY_[A-Z0-9_]+\Z', key):
        raise ValueError('toggleKey')
    if data['toggleModifier'] not in (None, 'ctrl', 'shift', 'alt'):
        raise ValueError('toggleModifier')
    if data['logLevel'] not in ('error', 'info'):
        raise ValueError('logLevel')
    return data


def _config_path(name):
    root = os.getcwd()
    if os.path.basename(root).lower() in ('win32', 'win64'):
        root = os.path.dirname(root)
    return os.path.join(root, 'mods', 'configs', 'incognito-for-screen-recording', name)


def load_config():
    defaults = _validate_config(_parse_config(DEFAULT_JSON))
    try:
        with open(_config_path('incognito-for-screen-recording.jsonc'), 'rb') as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise ValueError('file exceeds 64 KiB')
        overrides = _parse_config(raw)
        data = dict(defaults)
        for key in defaults:
            if key in overrides:
                data[key] = overrides[key]
        return _validate_config(data)
    except (IOError, OSError) as exc:
        if exc.errno != 2:
            _warn('Cannot read local config. Using packaged settings.')
    except (KeyError, ValueError, TypeError, OverflowError, RuntimeError):
        _warn('Invalid local config. Using packaged settings.')
    return defaults


SAVED_KEYS = GROUPS + ('garagePosition', 'displayMode', 'theme', 'transparency')


def load_saved(cfg):
    try:
        with open(_config_path('display.json'), 'rb') as stream:
            saved = json.loads(stream.read(4096).decode('utf-8-sig'))
        data = dict(cfg)
        keys = set(key for key in SAVED_KEYS if key in saved)
        for key in keys:
            data[key] = saved[key]
        return _validate_config(data), keys
    except (IOError, OSError) as exc:
        if exc.errno != 2:
            _warn('Cannot read saved settings.')
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError, RuntimeError):
        _warn('Invalid saved settings. Using config values.')
    return cfg, set()


def save_saved(cfg, keys):
    """Writes only what was set in the game: the other keys keep following config.jsonc."""
    path = _config_path('display.json')
    try:
        os.makedirs(os.path.dirname(path))
    except OSError:
        pass  # The folder usually exists already; open() reports real problems.
    try:
        with open(path, 'wb') as stream:
            stream.write(json.dumps(dict((key, cfg[key]) for key in keys)).encode('utf-8'))
    except (IOError, OSError) as exc:
        _warn(exc)
