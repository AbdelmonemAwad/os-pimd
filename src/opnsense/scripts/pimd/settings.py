#!/usr/local/bin/python3
#-
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
#
"""PIM Multicast's settings, read straight out of config.xml by element name
(models/OPNsense/Pimd/Pimd.xml - the names here are not free), for the installer and the package's
scripts, which run where no model can be loaded.

Nothing here writes. A config.xml that cannot be read gives off with read False, and every caller then
leaves pimd stopped: the plugin is off by default.

    settings.py enabled    {"enabled": ..., "interfaces": ..., "runs": ..., "read": ...}

"runs" is what the rc.conf.d template decides: on, with two interfaces at least switched on.
"""

import json
import sys
import xml.etree.ElementTree as ET

CONFIG = '/conf/config.xml'


def read(path=CONFIG):
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError):
        return {'enabled': False, 'interfaces': 0, 'runs': False, 'read': False}
    on = (root.findtext('OPNsense/Pimd/general/enabled') or '').strip() == '1'
    chosen = set()
    for row in root.findall('OPNsense/Pimd/interfaces/interface'):
        name = (row.findtext('interface') or '').strip()
        if name and (row.findtext('enabled') or '1').strip() == '1':
            chosen.add(name)
    return {'enabled': on, 'interfaces': len(chosen), 'runs': on and len(chosen) >= 2, 'read': True}


def main(argv):
    if argv[1:2] != ['enabled']:
        print('usage: settings.py enabled', file=sys.stderr)
        return 2
    print(json.dumps(read()))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
