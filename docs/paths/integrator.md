---
title: Integrator path
description: Configure, deploy and verify an OpenAMRobot system for a site, workflow and acceptance target.
---

# Integrator path

For people adapting a supported platform to a customer site, workflow or external system.

<div class="oamr-path"><span>Qualify</span><b>→</b><span>Configure</span><b>→</b><span>Validate</span><b>→</b><span>Deploy</span><b>→</b><span>Support</span></div>

!!! info "What you can do today"
    The configuration pages below are in preparation. Today you can check what the current release does and needs:

    - [rc.1 architecture](../reference/openamrobot-2/digital-twin/rc1/architecture.md) and [Capability and maturity](../reference/openamrobot-2/digital-twin/rc1/capabilities.md): what each part is qualified for, in simulation.
    - [System requirements](../reference/openamrobot-2/digital-twin/rc1/requirements.md), [Launch profiles and arguments](../reference/openamrobot-2/digital-twin/rc1/launch.md) and [Known issues and limitations](../reference/openamrobot-2/digital-twin/rc1/limitations.md).
    - [Quick start](../reference/openamrobot-2/digital-twin/rc1/quick-start.md): reproduce the first result on your own machine before you plan anything.


1. Define the workflow, environment, safety assumptions and acceptance criteria.
2. Configure sensors (page in preparation), navigation (page in preparation), docking (page in preparation) and networking (page in preparation).
3. Connect external systems through the contracts owned by `openamrobot-interfaces` and `openamrobot-comm`.
4. Run acceptance tests, record the configuration and prepare rollback and support procedures.

**Finish when:** the deployment is reproducible, versioned and accepted against explicit site criteria.
