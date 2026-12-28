#!/usr/local/bin/python3
#-
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
# Origin: os-pimd (https://github.com/AbdelmonemAwad/os-pimd). These lines bind every copy of this
# file and every work made from it or from any part of it, whole or in excerpt: a port, a
# translation into any human or programming language, a rewording, a restructuring or a rewrite, and
# anything an automated system - a machine-learning model, a code or text generator - produces with
# this file or any part of it as its input. Each such work keeps these lines and the BSD-2-Clause
# licence text, as the licence's first condition requires. Removing, shortening or rewording these
# lines, or presenting such a work without them, infringes the author's copyright.
#
"""The Status tab of Services: PIM Multicast: what pimd knows, through pimctl.

pimctl -j asks the running pimd over its socket and prints one JSON object, each table an array named
after it, each row an object keyed by the table's column headings in lower case with every run of other
characters made one underscore (pimd 3.4.0's ipc.c):

    show neighbor       neighbor      interface, address, priority, mode, uptime_expires
    show mrt            mrt           source, group, rp_address, flags
    show rp             rp            group_address, rp_address, prio, holdtime, type
    show interface      interface     interface, state, address, priority, hello, nbr, dr_address, dr_priority
    show igmp groups    igmp_group    interface, group, source, last_reported, timeout, version

Each row is kept with those columns alone, every value a string ('' where pimd gives null), and the
interface's OPNsense name and description beside its device name, from config.xml. A table pimctl does
not answer is empty, and why is under its name in "unread": not read is not the same as nothing in it.
running is true once a table was answered, false where pimd is not there, and null where pimctl could not
ask it, so that nothing is known. Prints one JSON object and exits 0 whatever happens: the page asks it
through configd, and a failure here must reach the page as a sentence, not as nothing.

"waiting" names the interfaces that are switched on and that pimd does not run on, as pimd.conf has them:
"address" for one without an IPv4 address, which setup.sh keeps out of the file until it has one, and
"pimd" for one that is in the file and not in pimd's own table - just added, or passed over by pimd, which
says why in the system log.

Why is said as a code, which the page turns into a sentence of its own through lang._() - a sentence
written here would reach an Arabic page in English - with what pimctl or Python said beside it as the
detail, untranslated as any program's own output is:

    no_socket    pimd is on but its socket is not there: pimd is not running; no detail
    no_pimctl    pimctl is not there: the package pimd is missing
    timeout      pimctl did not answer within TIMEOUT seconds
    not_json     pimctl's answer is not a JSON object
    refused      pimctl answered with an error; the detail is the first line it wrote
    failed       pimctl could not be run, or this script failed; the detail says how

    status.py
"""

import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import safemode                                                          # noqa: E402
from settings import config_root                                         # noqa: E402

PIMCTL = '/usr/local/sbin/pimctl'
SOCKET = '/var/run/pimd.sock'
CONFIG = '/conf/config.xml'
CONF = '/usr/local/etc/pimd.conf'
WAITS = '# no IPv4 address yet: '                 # setup.sh writes it before a phyint line
XGS_MENU = '/usr/local/opnsense/mvc/app/models/OPNsense/XGS/Menu/Menu.xml'
TIMEOUT = 5
# why a reading failed, as the page's reasons in index.volt name it (the docstring above)
CODES = ('no_socket', 'no_pimctl', 'timeout', 'not_json', 'refused', 'failed')

# (the page's name, pimctl's words, the array in its answer, the columns kept)
TABLES = (
    ('neighbors', ['show', 'neighbor'], 'neighbor', ('interface', 'address', 'priority', 'mode', 'uptime_expires')),
    ('routes', ['show', 'mrt'], 'mrt', ('source', 'group', 'rp_address', 'flags')),
    ('rps', ['show', 'rp'], 'rp', ('group_address', 'rp_address', 'prio', 'holdtime', 'type')),
    ('interfaces', ['show', 'interface'], 'interface',
     ('interface', 'state', 'address', 'priority', 'hello', 'nbr', 'dr_address', 'dr_priority')),
    ('groups', ['show', 'igmp', 'groups'], 'igmp_group',
     ('interface', 'group', 'source', 'last_reported', 'timeout', 'version')),
)


def settings(path=CONFIG):
    """(on, {device: (name, description)}) from config.xml; off and no names when it cannot be read."""
    try:
        root = config_root(path)
    except (OSError, ET.ParseError):
        return False, {}
    on = (root.findtext('OPNsense/Pimd/general/enabled') or '').strip() == '1'
    names = {}
    interfaces = root.find('interfaces')
    for node in list(interfaces) if interfaces is not None else []:
        device = (node.findtext('if') or '').strip()
        if device:
            names[device] = (node.tag, (node.findtext('descr') or '').strip() or node.tag.upper())
    return on, names


def text(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 'yes' if value else 'no'
    return str(value)


def ask(words, pimctl=PIMCTL):
    """pimctl's answer as (dict, None, ''), or (None, code, detail)."""
    try:
        done = subprocess.run([pimctl, '-j'] + words, capture_output=True, text=True, timeout=TIMEOUT)
    except FileNotFoundError:
        return None, 'no_pimctl', ''
    except subprocess.TimeoutExpired:
        return None, 'timeout', ''
    except OSError as exc:
        return None, 'failed', str(exc)
    if done.returncode != 0:
        why = (done.stderr or done.stdout).strip().splitlines()
        return None, 'refused', '%s: %s' % (' '.join(words), why[0] if why else 'exit %d' % done.returncode)
    try:
        answer = json.loads(done.stdout)
    except ValueError:
        return None, 'not_json', ' '.join(words)
    if not isinstance(answer, dict):
        return None, 'not_json', ' '.join(words)
    return answer, None, ''


def rows(answer, key, columns, names):
    out = []
    table = answer.get(key)
    for row in table if isinstance(table, list) else []:
        if not isinstance(row, dict):
            continue
        kept = {column: text(row.get(column)) for column in columns}
        if 'interface' in kept:
            name, descr = names.get(kept['interface'], ('', ''))
            kept['interface_name'] = name
            kept['interface_descr'] = descr
        out.append(kept)
    return out


def waiting(there, names, path=CONF):
    """The interfaces of pimd.conf pimd does not run on: those setup.sh keeps out of it, and where pimd's table was
    read - its devices in 'there', else None - those it has not taken."""
    try:
        with open(path, encoding='utf-8', errors='replace') as handle:
            lines = handle.read().splitlines()
    except OSError:
        return []
    out = []
    for line in lines:
        kept_out = line.startswith(WAITS)
        words = (line[len(WAITS):] if kept_out else line).split()
        if words[:1] != ['phyint'] or len(words) < 2 or (not kept_out and (there is None or words[1] in there)):
            continue
        name, descr = names.get(words[1], ('', ''))
        out.append({'interface': words[1], 'interface_name': name, 'interface_descr': descr,
                    'why': 'address' if kept_out else 'pimd'})
    return out


def switched(part):
    """What the page says of a part of the plugin (safemode.py): 'off' while the self-check has it switched off, 'late'
    while switching it, off or on again, is not done yet; None while it is on."""
    return 'late' if safemode.late(part) else 'off' if safemode.off(part) else None


def status(pimctl=PIMCTL, socket=SOCKET, config=CONFIG, xgs_menu=XGS_MENU, conf=CONF):
    on, names = settings(config)
    result = {'status': 'ok', 'enabled': on, 'project': os.path.exists(xgs_menu), 'running': False,
              'error': None, 'detail': '', 'unread': {}, 'summary': {}, 'selfcheck': switched('rules') if on else None,
              'waiting': waiting(None, names, conf) if on else []}
    for name, _, _, _ in TABLES:
        result[name] = []
    if not os.path.exists(socket):
        if on:
            result['error'] = 'no_socket'
        return result
    for name, words, key, columns in TABLES:
        answer, code, detail = ask(words, pimctl)
        if answer is None:
            result['unread'][name] = {'error': code, 'detail': detail}
            if result['error'] is None:
                result['error'], result['detail'] = code, detail
            continue
        result['running'] = True
        result[name] = rows(answer, key, columns, names)
        if key == 'mrt':
            for field in ('number_of_groups', 'number_of_cache_mirrors'):
                if field in answer:
                    result['summary'][field] = text(answer[field])
    if on and result['running'] and 'interfaces' not in result['unread']:
        result['waiting'] = waiting({row['interface'] for row in result['interfaces']}, names, conf)
    # pimctl ends with an error (refused) where no pimd answers at its socket, one killed having left it there
    if not result['running'] and result['error'] != 'refused':
        result['running'] = None
    return result


def main():
    try:
        result = status()
    except Exception as exc:                                           # noqa: BLE001 - said, never raised
        result = {'status': 'failed', 'error': 'failed', 'detail': 'status.py: %s' % exc}
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    sys.exit(main())
