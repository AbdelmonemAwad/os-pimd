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
 */

namespace OPNsense\Pimd\Api;

use OPNsense\Base\ApiMutableServiceControllerBase;
use OPNsense\Core\Backend;

/**
 * pimd as OPNsense runs its other services: start, stop, restart and status through configd's pimd
 * actions, which call the package's own rc script, and Apply as OPNsense's reconfigure - pimd stopped,
 * the filter reloaded so the plugin's PIM and IGMP rules follow the interfaces, pimd.conf and
 * /etc/rc.conf.d/pimd written from the templates, and pimd started again while it is on. A restart and
 * not a reload: whether pimd 3.4.0 reads its file again on SIGHUP is the lab's to say.
 */
class ServiceController extends ApiMutableServiceControllerBase
{
    protected static $internalServiceClass = '\OPNsense\Pimd\Pimd';
    protected static $internalServiceTemplate = 'OPNsense/Pimd';
    protected static $internalServiceEnabled = 'general.enabled';
    protected static $internalServiceName = 'pimd';
    /* pimctl's way to pimd, which pimd makes once it runs on its interfaces */
    private const SOCKET = '/var/run/pimd.sock';

    protected function invokeFirewallReload()
    {
        return true;
    }

    /**
     * Whether pimd is still there a moment after its start. The rc script answers for the start alone: pimd
     * goes to the background first and takes its interfaces after, and where it cannot - none of them has an
     * IPv4 address, another program routes multicast already - it says so in the system log and ends. Three
     * seconds at most, less once its socket is there; a status that says neither is not taken for its end.
     */
    private function stays()
    {
        for ($look = 0; $look < 6; $look++) {
            usleep(500000);
            if (($this->statusAction()['status'] ?? '') === 'stopped') {
                return false;
            }
            if (file_exists(self::SOCKET)) {
                return true;
            }
        }
        return true;
    }

    /**
     * Apply. On with settings pimd cannot start with - fewer than two interfaces, a candidate's interface
     * not among them - pimd is stopped and the files written all the same (the rc.conf.d template then
     * keeps it from starting at boot), and the answer says why it does not run. Failed as well when pimd
     * was started and ended at once.
     */
    public function reconfigureAction()
    {
        if (!$this->request->isPost()) {
            return ['status' => 'failed'];
        }
        $problems = $this->serviceEnabled() ? $this->getModel()->applyProblems() : [];
        if (empty($problems)) {
            $answer = parent::reconfigureAction();
            if (($answer['status'] ?? '') === 'ok' && $this->serviceEnabled() && !$this->stays()) {
                $answer = ['status' => 'failed'];
            }
            return $answer;
        }
        $backend = new Backend();
        $backend->configdRun('pimd stop');
        $backend->configdRun('filter reload skip_alias');
        $backend->configdpRun('template reload', ['OPNsense/Pimd']);
        return ['status' => 'failed', 'problems' => $problems];
    }

    /**
     * the Status tab: pimd's neighbours, routes, rendezvous points, interfaces and groups, through pimctl
     */
    public function showAction()
    {
        $result = json_decode((string)(new Backend())->configdRun('pimd show'), true);
        return is_array($result) ? $result : ['status' => 'failed', 'error' => gettext('No answer could be read.')];
    }
}
