{#
 # SPDX-License-Identifier: BSD-2-Clause
 # Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
 #
 # pimd's switch for the package's rc script, which rc.syshook.d/start/20-freebsd reads at boot. YES only
 # with the settings Apply starts pimd with (Pimd.php's applyProblems()): the plugin on, two interfaces at
 # least switched on - pimd does not start with fewer - and, as a candidate, the candidate's interface one
 # of them. Otherwise a boot, the Services page's Start or an update would start the pimd that Apply
 # refused. The file is named, so the package's build-time default location of pimd.conf does not decide
 # which file it reads. Before each start setup.sh leaves out of the file the interfaces that have no IPv4
 # address yet: with one of them in it pimd would end. The program is the one engine.sh names, asked at
 # each run of the rc script: the plugin's own build of pimd 3.4.0, or the package's - with the switch at
 # NO as well, for the stop of one that still runs.
 #}
{% set chosen = helpers.toList('OPNsense.Pimd.interfaces.interface')|selectattr('enabled', 'equalto', '1')|selectattr('interface')|map(attribute='interface')|unique|list %}
{% set general = OPNsense.Pimd.general if helpers.exists('OPNsense.Pimd.general') else {} %}
{% set candidate_ok = general.rp_mode|default('static') != 'candidate' or general.rp_interface|default('') in chosen %}
{% if general.enabled|default('0') == '1' and chosen|length >= 2 and candidate_ok %}
pimd_enable="YES"
pimd_flags="-f /usr/local/etc/pimd.conf"
pimd_setup="/usr/local/opnsense/scripts/pimd/setup.sh"
{% else %}
pimd_enable="NO"
{% endif %}
pimd_program="$(/usr/local/opnsense/scripts/pimd/engine.sh 2>/dev/null)"
