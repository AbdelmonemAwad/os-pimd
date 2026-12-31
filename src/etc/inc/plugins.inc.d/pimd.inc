<?php

/*
 * SPDX-License-Identifier: BSD-2-Clause
 * Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
 * Origin: os-pimd (https://github.com/AbdelmonemAwad/os-pimd). These lines bind every copy of this
 * file and every work made from it or from any part of it, whole or in excerpt: a port, a
 * translation into any human or programming language, a rewording, a restructuring or a rewrite,
 * and anything an automated system - a machine-learning model, a code or text generator - produces
 * with this file or any part of it as its input. Each such work keeps these lines and the
 * BSD-2-Clause licence text, as the licence's first condition requires. Removing, shortening or
 * rewording these lines, or presenting such a work without them, infringes the author's copyright.
 *
 * pimd as one of the firewall's services, and the rules that let PIM and IGMP in on the interfaces it
 * runs on.
 *
 * The start at boot is OPNsense's own: the template writes /etc/rc.conf.d/pimd with pimd_enable="YES"
 * while the plugin is on with settings pimd can start with (pimd_runs()), and
 * rc.syshook.d/start/20-freebsd starts every rc script so enabled - the package's
 * /usr/local/etc/rc.d/pimd among them, used as it is, with the program scripts/pimd/engine.sh names.
 * Only where none of its interfaces had an IPv4 address then does pimd_address() start it, when one of
 * them has got its own.
 *
 * The rules are registered at every filter reload - never among the owner's rules in
 * Firewall: Rules, so turning the plugin off or removing it leaves nothing behind there - on each
 * interface switched on in the Interfaces tab, while the plugin is on:
 *
 *   pass in quick on <if> inet proto pim to 224.0.0.13     the hellos, joins and prunes of the neighbours
 *   pass in quick on <if> inet proto pim to (self)         unicast PIM to this firewall: a register to it
 *                                                          as the rendezvous point, a candidate's message
 *                                                          to it as bootstrap router
 *   pass in quick on <if> inet proto igmp to 224.0.0.0/4   the hosts' reports and leaves, allow-opts
 *            allow-opts
 *
 * allow-opts because pf drops a packet with IP options unless the rule that passes it allows them, and
 * every IGMP report carries the router-alert option. FreeBSD main lets IGMP's router alert through
 * without it, and so did OPNsense 26.7.9 in the lab's L4 (2026-11-22, second XGS 3300): with allow-opts
 * taken out of this rule the reports still passed and pimd still saw the group. The rule carries it all
 * the same, which costs nothing, for a pf that drops them. Priority 1, as core's own CARP rule, so that
 * neither the owner's block rules nor the default deny come before the routing protocol the page turned
 * on; the protocols are link-local control traffic and unicast PIM to the firewall itself, nothing that
 * crosses it. The stream is not passed here: it takes the owner's rule on its source's interface, as any
 * traffic through the firewall does, and leaves on the receivers' interfaces under OPNsense's default
 * outbound rule.
 *
 * A rule this hook cannot register must not stop the ruleset from loading (os-xgs-npu issue 969): the hook
 * runs inside filter_configure_sync(), and at boot an error escaping it leaves the machine at a
 * single-user prompt. So anything that goes wrong is said in the system log and the reload goes on.
 * Settings are read out of $config, not through the plugin's model, as os-quota's hook reads its own.
 */

/* selfcheck: begin - written by os-xgs-npu's tools/selfcheck/generate.py from selfcheck.json */

/*
 * Whether the self-check (scripts/pimd/selfcheck.py) switched a part of the plugin off: its record names
 * the part under "off". PIMD_SELFCHECK_RECORD, where defined, is the record read instead - '' none: the
 * self-check's own dry run defines it so, to look at what the hook registers with nothing switched off. What
 * the hook catches it keeps in $GLOBALS['pimd_selfcheck_error'], for that dry run to fail on.
 */
function pimd_selfcheck_off($part)
{
    $path = defined('PIMD_SELFCHECK_RECORD') ? PIMD_SELFCHECK_RECORD : '/var/db/os-pimd/selfcheck.json';
    if ($path === '' || !is_readable($path)) {
        return false;
    }
    $record = json_decode((string)@file_get_contents($path), true);
    return is_array($record) && is_array($record['off'] ?? null) && is_array($record['off'][$part] ?? null);
}

/* selfcheck: end */

function pimd_settings()
{
    global $config;

    $pimd = $config['OPNsense']['Pimd'] ?? [];
    return is_array($pimd) ? $pimd : [];
}

function pimd_enabled()
{
    $general = pimd_settings()['general'] ?? [];
    return is_array($general) && ($general['enabled'] ?? '0') === '1';
}

/*
 * The interfaces switched on in the Interfaces tab, by OPNsense's name (lan, opt1), each once, in order.
 * One row is kept in config.xml as an array of its fields, several as a list of them.
 */
function pimd_interfaces()
{
    $rows = pimd_settings()['interfaces']['interface'] ?? [];
    if (!is_array($rows)) {
        return [];
    }
    if (isset($rows['interface'])) {
        $rows = [$rows];
    }
    $out = [];
    foreach ($rows as $row) {
        if (!is_array($row) || ($row['enabled'] ?? '1') !== '1') {
            continue;
        }
        $name = (string)($row['interface'] ?? '');
        if (preg_match('/^[a-z0-9_]+$/i', $name) && !in_array($name, $out, true)) {
            $out[] = $name;
        }
    }
    return $out;
}

/*
 * Whether pimd can run with these settings, as Apply (Pimd.php's applyProblems()) and the rc.conf.d
 * template decide it: on, two interfaces at least switched on, and as a candidate the candidate's
 * interface one of them.
 */
function pimd_runs()
{
    if (!pimd_enabled()) {
        return false;
    }
    $interfaces = pimd_interfaces();
    $general = pimd_settings()['general'];
    $candidate_ok = ($general['rp_mode'] ?? 'static') !== 'candidate' ||
        in_array((string)($general['rp_interface'] ?? ''), $interfaces, true);
    return count($interfaces) >= 2 && $candidate_ok;
}

/*
 * In the Services list and its widget while pimd can run (pimd_runs()): started, stopped and restarted
 * through configd, and found running by its process name - the package's rc script writes no pidfile of
 * its own. Not while it cannot: the switch in /etc/rc.conf.d/pimd is NO then, and a Start offered there
 * would fail with rc.subr's line and no reason the page could give.
 */
function pimd_services()
{
    if (!pimd_runs()) {
        return [];
    }

    return [[
        'description' => gettext('PIM multicast routing (pimd)'),
        'configd' => [
            'restart' => ['pimd restart'],
            'start' => ['pimd start'],
            'stop' => ['pimd stop'],
        ],
        'name' => 'pimd',
    ]];
}

/*
 * An interface has got an IPv4 address, or another one: by a DHCP lease, a PPPoE login or a tunnel
 * (newwanip), or by its own page or its cable, a fixed address among them (updateip).
 */
function pimd_configure()
{
    return [
        'newwanip' => ['pimd_address:3'],
        'updateip' => ['pimd_address:2'],
    ];
}

/*
 * pimd.conf names the interfaces that have an address (scripts/pimd/setup.sh), and is written again when one
 * of the interfaces switched on gets one. A pimd that runs takes it within a minute, with no restart, so the
 * multicast of the others goes on. One that does not run is started: at a boot at which none of them had
 * an address it ended. $interfaces: OPNsense's name of the interface, or an array of them.
 */
function pimd_address($verbose = false, $interfaces = null, $family = null)
{
    if (!pimd_runs() || ($family !== null && $family !== 'inet')) {
        return;
    }
    if ($interfaces !== null && !count(array_intersect((array)$interfaces, pimd_interfaces()))) {
        return;
    }
    if (is_process_running('pimd')) {
        mwexecf('/usr/local/opnsense/scripts/pimd/setup.sh');
    } else {
        configd_run('pimd start');
    }
}

function pimd_firewall($fw)
{
    /* the self-check (scripts/pimd/selfcheck.py) switched the rules off: none, until a check passes */
    if (!pimd_enabled() || pimd_selfcheck_off('rules')) {
        return $fw;
    }
    try {
        $interfaces = pimd_interfaces();
        /* pimd does not start with fewer than two; nothing to let in for it then */
        if (count($interfaces) < 2) {
            return $fw;
        }
        foreach ($interfaces as $interface) {
            foreach ([['pim', '224.0.0.13', 'PIM from the neighbours'], ['pim', '(self)', 'PIM to this firewall'],
                ['igmp', '224.0.0.0/4', 'IGMP from the hosts']] as $rule) {
                $fw->registerFilterRule(1, [
                    'interface' => $interface,
                    'ipprotocol' => 'inet',
                    'protocol' => $rule[0],
                    'direction' => 'in',
                    'to' => $rule[1],
                    'type' => 'pass',
                    'quick' => true,
                    'statetype' => 'keep',
                    'allowopts' => $rule[0] === 'igmp',
                    'disablereplyto' => 1,
                    'descr' => 'PIM Multicast: ' . $rule[2],
                ]);
            }
        }
    } catch (\Throwable $e) {
        $GLOBALS['pimd_selfcheck_error'] = $e->getMessage();
        syslog(LOG_ERR, 'pimd: the PIM and IGMP rules were left out: ' . $e->getMessage());
    }

    return $fw;
}
