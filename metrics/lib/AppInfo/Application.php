<?php

declare(strict_types=1);

/**
 * SPDX-FileCopyrightText: 2026 The Metrics app authors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

namespace OCA\Metrics\AppInfo;

use OCP\AppFramework\App;
use OCP\AppFramework\Bootstrap\IBootContext;
use OCP\AppFramework\Bootstrap\IBootstrap;
use OCP\AppFramework\Bootstrap\IRegistrationContext;

final class Application extends App implements IBootstrap {
	public const APP_ID = 'metrics';

	public function __construct(array $urlParams = []) {
		parent::__construct(self::APP_ID, $urlParams);
	}

	public function register(IRegistrationContext $context): void {
		// Intentionally empty in the skeleton (TASK-007).
		// Never register background jobs, OCS capabilities or public pages (REQ-018).
		// The admin-only navigation entry is added in TASK-008.
	}

	public function boot(IBootContext $context): void {
	}
}
