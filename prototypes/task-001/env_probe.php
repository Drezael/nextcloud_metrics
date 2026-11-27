<?php
// TASK-001: Laufzeitprofil einer Instanz erfassen (nur lesend).
require_once __DIR__ . '/../lib/boot.php';

use OCP\Server;

ncm_run(function (): array {
	$config = Server::get(\OCP\IConfig::class);
	$db = Server::get(\OCP\IDBConnection::class);
	$cf = Server::get(\OCP\ICacheFactory::class);
	$lock = Server::get(\OCP\Lock\ILockingProvider::class);
	$um = Server::get(\OCP\IUserManager::class);
	$dbVersion = $db->executeQuery('SELECT VERSION()')->fetchOne(); // nur Laborinventar, kein App-Erfassungsweg
	return [
		'db_type' => $config->getSystemValueString('dbtype'),
		'db_version' => $dbVersion,
		'memcache.local' => $config->getSystemValue('memcache.local', null),
		'memcache.distributed' => $config->getSystemValue('memcache.distributed', null),
		'memcache.locking' => $config->getSystemValue('memcache.locking', null),
		'filelocking.enabled' => $config->getSystemValueBool('filelocking.enabled', true),
		'filelocking.ttl' => $config->getSystemValue('filelocking.ttl', null),
		'cacheFactory.isAvailable' => $cf->isAvailable(),
		'cacheFactory.isLocalCacheAvailable' => $cf->isLocalCacheAvailable(),
		'distributed_class' => get_class($cf->createDistributed('ncm-probe')),
		'locking_class' => get_class($cf->createLocking('ncm-probe')),
		'lockingProvider' => get_class($lock),
		'user_backends' => array_map(fn ($b) => get_class($b), $um->getBackends()),
		'max_execution_time_cli' => ini_get('max_execution_time'),
		'apc.enable_cli' => ini_get('apc.enable_cli'),
		'extensions' => array_values(array_intersect(get_loaded_extensions(), ['apcu', 'redis', 'ldap', 'pdo_mysql', 'pdo_pgsql', 'pdo_sqlite', 'imagick', 'gmp', 'curl'])),
	];
});
