#!/usr/local/bin/python3
#-
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
#
"""The Status tab of Services: PIM Multicast: what pimd knows, through pimctl (settled point 10).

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
not answer is empty, and why is said once. Prints one JSON object and exits 0 whatever happens: the page
asks it through configd, and a failure here must reach the page as a sentence, not as nothing.

    status.py
"""

import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

PIMCTL = '/usr/local/sbin/pimctl'
SOCKET = '/var/run/pimd.sock'
CONFIG = '/conf/config.xml'
XGS_MENU = '/usr/local/opnsense/mvc/app/models/OPNsense/XGS/Menu/Menu.xml'
TIMEOUT = 5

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
        root = ET.parse(path).getroot()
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
    """pimctl's answer as a dict, or (None, why)."""
    try:
        done = subprocess.run([pimctl, '-j'] + words, capture_output=True, text=True, timeout=TIMEOUT)
    except FileNotFoundError:
        return None, 'pimctl is not installed: the package pimd is missing.'
    except subprocess.TimeoutExpired:
        return None, 'pimctl did not answer within %d s.' % TIMEOUT
    except OSError as exc:
        return None, 'pimctl could not be run: %s' % exc
    if done.returncode != 0:
        why = (done.stderr or done.stdout).strip().splitlines()
        return None, 'pimctl %s: %s' % (' '.join(words), why[0] if why else 'exit %d' % done.returncode)
    try:
        answer = json.loads(done.stdout)
    except ValueError:
        return None, 'pimctl %s: the answer is not JSON.' % ' '.join(words)
    if not isinstance(answer, dict):
        return None, 'pimctl %s: the answer is not a JSON object.' % ' '.join(words)
    return answer, None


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


def status(pimctl=PIMCTL, socket=SOCKET, config=CONFIG, xgs_menu=XGS_MENU):
    on, names = settings(config)
    result = {'status': 'ok', 'enabled': on, 'project': os.path.exists(xgs_menu), 'running': False,
              'error': None, 'summary': {}}
    for name, _, _, _ in TABLES:
        result[name] = []
    if not os.path.exists(socket):
        result['error'] = 'pimd is not running: its socket %s is not there.' % socket if on else None
        return result
    for name, words, key, columns in TABLES:
        answer, why = ask(words, pimctl)
        if answer is None:
            result['error'] = result['error'] or why
            continue
        result['running'] = True
        result[name] = rows(answer, key, columns, names)
        if key == 'mrt':
            for field in ('number_of_groups', 'number_of_cache_mirrors'):
                if field in answer:
                    result['summary'][field] = text(answer[field])
    return result


def main():
    try:
        result = status()
    except Exception as exc:                                           # noqa: BLE001 - said, never raised
        result = {'status': 'failed', 'error': 'status.py: %s' % exc}
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    sys.exit(main())
