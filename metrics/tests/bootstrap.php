<?php

declare(strict_types=1);

/**
 * SPDX-FileCopyrightText: 2026 The Metrics app authors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

// Unit tests run without a Nextcloud server: OCP interfaces come from nextcloud/ocp.
// Integration with a real server is covered by tests/smoke/lab_install_smoke.sh.
$loader = require __DIR__ . '/../vendor/autoload.php';
// nextcloud/ocp ships the public API without an autoload section.
$loader->addPsr4('OCP\\', __DIR__ . '/../vendor/nextcloud/ocp/OCP/', true);
$loader->addPsr4('NCU\\', __DIR__ . '/../vendor/nextcloud/ocp/NCU/', true);
