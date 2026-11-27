<?php
// TASK-004: Probe fuer Koordinations-Testfaelle. Ein Prozess = ein "Client-Request".
// ENV: ACTION, STORE (appdata|appconfig), GEN, WORK_ID, START_AT (Barriere, Unix-Zeit), LEASE, GRACE,
//      SLEEP, SKIP_SAFETY, FAULT_PARTIAL_WRITE
require_once __DIR__ . '/../lib/boot.php';
require_once __DIR__ . '/Coordinator.php';

use OCP\Server;

ncm_run(function (): array {
	$action = getenv('ACTION') ?: 'read';
	$storeName = getenv('STORE') ?: 'appdata';
	$store = $storeName === 'appconfig'
		? new AppConfigControlStore(Server::get(\OCP\IAppConfig::class))
		: new AppDataControlStore(Server::get(\OCP\Files\AppData\IAppDataFactory::class));
	$lp = Server::get(\OCP\Lock\ILockingProvider::class);
	$coord = new Coordinator($lp, Server::get(\OCP\IConfig::class), $store,
		(int)(getenv('LEASE') ?: 60), (int)(getenv('GRACE') ?: 30));
	$work = array_map(fn ($i) => "W$i", range(1, 10));
	$host = gethostname();
	$barrier = function () {
		$at = (float)(getenv('START_AT') ?: 0);
		while (microtime(true) < $at) {
			usleep(1000);
		}
		return microtime(true);
	};
	$base = ['action' => $action, 'store' => $store->name(), 'host' => $host, 'pid' => getmypid(), 'lockingProvider' => get_class($lp)];

	switch ($action) {
		case 'reset':
			$store->wipe();
			return $base + ['done' => true];
		case 'safety':
			return $base + $coord->safety();
		case 'start':
			$t = $barrier();
			$r = $coord->startOrJoin('manual', $work, getenv('SKIP_SAFETY') === '1');
			return $base + ['t' => $t, 'r' => $r];
		case 'claim':
			$t = $barrier();
			return $base + ['t' => $t, 'r' => $coord->claim(getenv('GEN'), getenv('WORK_ID') ?: null)];
		case 'claim_loop':
			$barrier();
			$done = [];
			for ($i = 0; $i < 50; $i++) {
				$c = $coord->claim(getenv('GEN'));
				if ($c['result'] === 'BUSY_LOCK') {
					continue;
				}
				if ($c['result'] !== 'CLAIMED') {
					break;
				}
				usleep(50000); // "Arbeit" ausserhalb der Sperre
				$m = $coord->commit(getenv('GEN'), $c['work'], $c['token']);
				$done[] = [$c['work'], $m['result']];
			}
			return $base + ['claimed' => $done];
		case 'late':
			// Claim, dann ueber Lease hinaus "arbeiten", dann Commit versuchen
			$c = $coord->claim(getenv('GEN'), getenv('WORK_ID'));
			$t0 = time();
			sleep((int)getenv('SLEEP'));
			$m = isset($c['token']) ? $coord->commit(getenv('GEN'), getenv('WORK_ID'), $c['token']) : null;
			return $base + ['claim' => $c, 'claimed_at' => $t0, 'commit_at' => time(), 'commit' => $m];
		case 'claim_commit':
			$barrier();
			$c = $coord->claim(getenv('GEN'), getenv('WORK_ID'));
			$m = isset($c['token']) ? $coord->commit(getenv('GEN'), getenv('WORK_ID'), $c['token']) : null;
			return $base + ['at' => time(), 'claim' => $c, 'commit' => $m];
		case 'hold_and_crash':
			// Sperre nehmen und Prozess hart beenden (Absturz mit gehaltener Sperre)
			$lp->acquireLock(Coordinator::KEY, \OCP\Lock\ILockingProvider::LOCK_EXCLUSIVE);
			file_put_contents('/tmp/ncm-crash-acquired', (string)time());
			posix_kill(getmypid(), SIGKILL);
			return $base;
		case 'try_lock':
			try {
				$lp->acquireLock(Coordinator::KEY, \OCP\Lock\ILockingProvider::LOCK_EXCLUSIVE);
				$lp->releaseLock(Coordinator::KEY, \OCP\Lock\ILockingProvider::LOCK_EXCLUSIVE);
				return $base + ['acquired' => true, 'at' => time()];
			} catch (\OCP\Lock\LockedException $e) {
				return $base + ['acquired' => false, 'at' => time()];
			}
		case 'cache_put':
			Server::get(\OCP\ICacheFactory::class)->createDistributed('ncm_proto')->set('payload-block-1', 'x', 3600);
			return $base + ['put' => true];
		case 'cache_get':
			$v = Server::get(\OCP\ICacheFactory::class)->createDistributed('ncm_proto')->get('payload-block-1');
			return $base + ['present' => $v !== null];
		case 'read':
		default:
			return $base + ['doc' => $store->read()];
	}
});
