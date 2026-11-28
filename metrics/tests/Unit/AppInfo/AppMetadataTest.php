<?php

declare(strict_types=1);

/**
 * SPDX-FileCopyrightText: 2026 The Metrics app authors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

namespace OCA\Metrics\Tests\Unit\AppInfo;

use OCA\Metrics\AppInfo\Application;
use OCP\AppFramework\App;
use OCP\AppFramework\Bootstrap\IBootstrap;
use PHPUnit\Framework\TestCase;

/**
 * Static checks of the app metadata against DEC-032 (identity, licence),
 * TASK-001 (supported versions) and REQ-018 (no jobs, no external API).
 */
final class AppMetadataTest extends TestCase {
	private const APP_ROOT = __DIR__ . '/../../..';

	private \SimpleXMLElement $info;

	protected function setUp(): void {
		$xml = simplexml_load_file(self::APP_ROOT . '/appinfo/info.xml');
		self::assertNotFalse($xml, 'appinfo/info.xml must be well-formed');
		$this->info = $xml;
	}

	public function testIdentityMatchesDecision(): void {
		self::assertSame('metrics', Application::APP_ID);
		self::assertSame(Application::APP_ID, (string)$this->info->id);
		self::assertSame('Metrics', (string)$this->info->name);
		self::assertSame('Metrics', (string)$this->info->namespace);
		self::assertSame('AGPL-3.0-or-later', (string)$this->info->licence);
		self::assertSame('metrics', basename(realpath(self::APP_ROOT)), 'app directory name must equal the app id');
	}

	public function testSupportedVersionRangeMatchesMatrix(): void {
		$nc = $this->info->dependencies->nextcloud;
		self::assertSame('33', (string)$nc['min-version']);
		self::assertSame('35', (string)$nc['max-version']);
		$php = $this->info->dependencies->php;
		self::assertSame('8.2', (string)$php['min-version']);
		self::assertSame('8.5', (string)$php['max-version']);
	}

	public function testNoBackgroundJobsCommandsOrHooksDeclared(): void {
		// openmetrics: the server-side OpenMetrics exporter would be an external metrics API.
		foreach (['background-jobs', 'commands', 'repair-steps', 'settings', 'activity', 'collaboration', 'sabre', 'trash', 'versions', 'openmetrics', 'dashboard'] as $element) {
			self::assertCount(0, $this->info->{$element}, "info.xml must not declare <$element> (REQ-018)");
		}
	}

	public function testNoNavigationBeforeAdminGate(): void {
		// The admin-only navigation entry is registered by TASK-008 together with the server-side gate.
		self::assertCount(0, $this->info->navigations);
	}

	public function testRoutesContainNoOcsOrPublicRoutes(): void {
		$routes = require self::APP_ROOT . '/appinfo/routes.php';
		self::assertIsArray($routes);
		self::assertSame(['routes'], array_keys($routes), 'only internal routes are allowed (no ocs/resources)');
		self::assertSame([], $routes['routes']);
	}

	public function testApplicationUsesBootstrapApi(): void {
		$class = new \ReflectionClass(Application::class);
		self::assertTrue($class->isSubclassOf(App::class));
		self::assertTrue($class->implementsInterface(IBootstrap::class));
		self::assertTrue($class->isFinal());
	}
}
