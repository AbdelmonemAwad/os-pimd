<?php

/*
 * SPDX-License-Identifier: BSD-2-Clause
 * Copyright (c) 2026 Abdelmonem Awad <eg2@live.com>
 * Origin: os-pimd (https://github.com/AbdelmonemAwad/os-pimd). Any copy, port, translation or
 * rewrite of this file, by any person or tool, must keep these lines and the BSD-2-Clause licence
 * text; removing them infringes the author's copyright.
 */

namespace OPNsense\Pimd\Api;

use OPNsense\Base\ApiMutableServiceControllerBase;
use OPNsense\Core\Backend;

/**
 * pimd as OPNsense runs its other services: start, stop, restart and status through configd's pimd
 * actions, which call the package's own rc script, and Apply as OPNsense's reconfigure - pimd stopped,
 * the filter reloaded so the plugin's PIM and IGMP rules follow the interfaces, pimd.conf and
 * /etc/rc.conf.d/pimd written from the templates, and pimd started again while it is on. A restart and
 * not a reload: whether pimd 3.4.0 reads its file again on SIGHUP is the lab's to say (settled point 9).
 */
class ServiceController extends ApiMutableServiceControllerBase
{
    protected static $internalServiceClass = '\OPNsense\Pimd\Pimd';
    protected static $internalServiceTemplate = 'OPNsense/Pimd';
    protected static $internalServiceEnabled = 'general.enabled';
    protected static $internalServiceName = 'pimd';

    protected function invokeFirewallReload()
    {
        return true;
    }

    /**
     * Apply. On with settings pimd cannot start with - fewer than two interfaces, a candidate's interface
     * not among them - pimd is stopped and the files written all the same (the rc.conf.d template then
     * keeps it from starting at boot), and the answer says why it does not run.
     */
    public function reconfigureAction()
    {
        if (!$this->request->isPost()) {
            return ['status' => 'failed'];
        }
        $problems = $this->serviceEnabled() ? $this->getModel()->applyProblems() : [];
        if (empty($problems)) {
            return parent::reconfigureAction();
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
