{#
 # SPDX-License-Identifier: BSD-2-Clause
 # Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
 #
 # pimd's switch for the package's rc script, which rc.syshook.d/start/20-freebsd reads at boot. YES only
 # while the plugin is on with two interfaces at least switched on: pimd does not start with fewer. The
 # file is named, so the package's build-time default location of pimd.conf does not decide which file
 # it reads.
 #}
{% set count = helpers.toList('OPNsense.Pimd.interfaces.interface')|selectattr('enabled', 'equalto', '1')|selectattr('interface')|map(attribute='interface')|unique|list|length %}
{% if helpers.exists('OPNsense.Pimd.general.enabled') and OPNsense.Pimd.general.enabled == '1' and count >= 2 %}
pimd_enable="YES"
pimd_flags="-f /usr/local/etc/pimd.conf"
{% else %}
pimd_enable="NO"
{% endif %}
