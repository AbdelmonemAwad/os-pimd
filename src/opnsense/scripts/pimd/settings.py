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
"""PIM Multicast's settings, read straight out of config.xml by element name
(models/OPNsense/Pimd/Pimd.xml - the names here are not free), for the installer and the package's
scripts, which run where no model can be loaded.

Nothing here writes. A config.xml that cannot be read gives off with read False, and every caller then
leaves pimd stopped: the plugin is off by default. One that is being saved is waited for (config_root()).

    settings.py enabled    {"enabled": ..., "interfaces": ..., "runs": ..., "read": ...}

"runs" is what the rc.conf.d template decides, and what Apply asks (Pimd.php's applyProblems()): on,
with two interfaces at least switched on and, as a candidate, the candidate's interface one of them.
"""

import json
import sys
import time
import xml.etree.ElementTree as ET

CONFIG = '/conf/config.xml'
SAVE_WAIT = 5.0         # seconds a save of config.xml under way is waited for, at most
SAVE_LOOK = 0.1         # and between two looks at it meanwhile


def config_root(path=CONFIG):
    """config.xml's root element. OPNsense saves the file in place: Config::save() empties it, builds the new text
    and only then writes it, so a read that meets a save finds nothing in it, or a text without its end. It is
    looked at again until it is whole, SAVE_WAIT seconds at most; one that stays broken is an error, as it is to
    ET.parse(), and one that is not there is one at once. It is read in one piece: a save between two would
    spoil what began whole. OPNsense's lock is not waited for: a page's action holds it over a whole file."""
    give_up = time.monotonic() + SAVE_WAIT
    while True:
        try:
            with open(path, 'rb') as handle:
                text = handle.read()
            return ET.fromstring(text)
        except ET.ParseError:
            if time.monotonic() >= give_up:
                raise
        time.sleep(SAVE_LOOK)


def read(path=CONFIG):
    try:
        root = config_root(path)
    except (OSError, ET.ParseError):
        return {'enabled': False, 'interfaces': 0, 'runs': False, 'read': False}
    on = (root.findtext('OPNsense/Pimd/general/enabled') or '').strip() == '1'
    chosen = set()
    for row in root.findall('OPNsense/Pimd/interfaces/interface'):
        name = (row.findtext('interface') or '').strip()
        if name and (row.findtext('enabled') or '1').strip() == '1':
            chosen.add(name)
    general = root.find('OPNsense/Pimd/general')
    mode = ((general.findtext('rp_mode') if general is not None else None) or 'static').strip()
    candidate = ((general.findtext('rp_interface') if general is not None else None) or '').strip()
    candidate_ok = mode != 'candidate' or candidate in chosen
    return {'enabled': on, 'interfaces': len(chosen), 'runs': on and len(chosen) >= 2 and candidate_ok, 'read': True}


def main(argv):
    if argv[1:2] != ['enabled']:
        print('usage: settings.py enabled', file=sys.stderr)
        print('settings.py, from os-pimd (https://github.com/AbdelmonemAwad/os-pimd)', file=sys.stderr)
        return 2
    print(json.dumps(read()))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
