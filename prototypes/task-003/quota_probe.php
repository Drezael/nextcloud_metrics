<?php
// TASK-003: Prototyp Quota-Leseweg (BLOCK-001). Wegwerfcode, kein Produktcode.
// MODE=c1       : Kandidat C1 fuer alle UIDs: IUser::getQuota()/getQuotaBytes() + IUserMountCache + IFileAccess
//                 (keine Dateisystem-Initialisierung, kein getUserFolder, keine direkte Core-DB-Abfrage).
// MODE=negative : Referenzpfad der provisioning_api (getUserFolder()->getStorage()->getCache()->get(''))
//                 fuer genau eine UID (UID=...), um Seiteneffekte nachzuweisen. Nur fuer Opferkonten verwenden.
require_once __DIR__ . '/../lib/boot.php';
require_once __DIR__ . '/../task-002/InventoryWalker.php';

use OCP\Files\Cache\IFileAccess;
use OCP\Files\Config\IUserMountCache;
use OCP\Files\FileInfo;
use OCP\IConfig;
use OCP\IUserManager;
use OCP\Server;

final class QuotaReadC1 {
	public function __construct(
		private IUserManager $um,
		private IUserMountCache $mountCache,
		private IFileAccess $fileAccess,
		private IConfig $config,
	) {
	}

	/** Liefert eine typisierte Zeile; unbekannt ist nie 0 (REQ-004/005, Q17). */
	public function read(string $uid): array {
		$row = ['uid' => $uid, 'quotaKind' => 'unknown', 'quotaBytes' => null, 'usedBytes' => null, 'freeBytes' => null,
			'utilizationPercent' => null, 'status' => 'error', 'errorCode' => null];
		if ($this->config->getSystemValueBool('quota_include_external_storage', false)) {
			$row['errorCode'] = 'UNSUPPORTED_QUOTA_SEMANTICS'; // Verbrauch inkl. externer Speicher nicht ohne FS-Setup lesbar
			return $row;
		}
		try {
			$user = $this->um->get($uid);
		} catch (\Throwable $e) {
			$row['errorCode'] = 'BACKEND_UNAVAILABLE';
			$row['exception'] = get_class($e);
			return $row;
		}
		if ($user === null) {
			$row['errorCode'] = 'USER_NOT_RESOLVABLE';
			return $row;
		}
		$row['displayName'] = $user->getDisplayName();
		$row['enabled'] = $user->isEnabled();
		$row['quotaRaw'] = $user->getQuota();
		$qb = $user->getQuotaBytes();
		$row['quotaBytesRaw'] = $qb;
		if ($qb === FileInfo::SPACE_UNLIMITED || $row['quotaRaw'] === 'none') {
			$row['quotaKind'] = 'unlimited';
		} elseif (is_int($qb) || (is_float($qb) && $qb >= 0)) {
			$row['quotaKind'] = $qb >= 0 ? 'limited' : 'unknown';
			$row['quotaBytes'] = $qb >= 0 ? (int)$qb : null;
		}

		// Home-Mount nur aus dem Mount-Cache (keine Initialisierung)
		$home = null;
		foreach ($this->mountCache->getMountsForUser($user) as $m) {
			if ($m->getMountPoint() === '/' . $uid . '/') {
				$home = $m;
				break;
			}
		}
		if ($home === null) {
			$row['status'] = 'not_initialized';
			$row['errorCode'] = 'HOME_NOT_INITIALIZED'; // Nextcloud kennt (noch) keinen Home-Storage -> Verbrauch unbekannt
			return $row;
		}
		$row['homeProvider'] = $home->getMountProvider();
		$entry = $this->fileAccess->getByPathInStorage('files', $home->getStorageId());
		if ($entry === null) {
			$row['errorCode'] = 'FILES_ENTRY_MISSING';
			return $row;
		}
		$size = $entry->getSize();
		if (!is_numeric($size) || $size < 0) {
			$row['errorCode'] = 'USAGE_UNSCANNED';
			$row['rawSize'] = $size;
			return $row;
		}
		$used = (int)$size;
		$row['usedBytes'] = $used;
		if ($row['quotaKind'] === 'limited') {
			$row['freeBytes'] = max(0, $row['quotaBytes'] - $used);
			$row['utilizationPercent'] = $row['quotaBytes'] > 0 ? round($used / $row['quotaBytes'] * 100, 2) : null; // Nullquota: keine Division
		}
		if ($row['quotaKind'] !== 'unknown') {
			$row['status'] = 'ok';
			$row['errorCode'] = null;
		} else {
			$row['errorCode'] = 'QUOTA_UNAVAILABLE';
		}
		return $row;
	}
}

ncm_run(function (): array {
	$mode = getenv('MODE') ?: 'c1';
	$um = Server::get(IUserManager::class);
	if ($mode === 'negative') {
		$uid = getenv('UID') ?: '';
		$root = Server::get(\OCP\Files\IRootFolder::class);
		$out = ['mode' => 'negative', 'uid' => $uid];
		try {
			$info = $root->getUserFolder($uid)->getStorage()->getCache()->get('');
			$out['reference_used'] = $info === false || $info === null ? null : $info->getSize();
		} catch (\Throwable $e) {
			$out['exception'] = get_class($e) . ': ' . $e->getMessage();
		}
		return $out;
	}
	$reader = new QuotaReadC1($um, Server::get(IUserMountCache::class), Server::get(IFileAccess::class), Server::get(IConfig::class));
	$only = getenv('ONLY') ? explode(',', getenv('ONLY')) : null;
	$uids = $only ?? (new InventoryWalker($um, 50))->walkAll()->uids();
	$rows = [];
	$t = microtime(true);
	foreach ($uids as $uid) {
		$rows[$uid] = $reader->read($uid);
	}
	return ['mode' => 'c1', 'ms' => (int)((microtime(true) - $t) * 1000), 'count' => count($rows), 'rows' => $rows,
		'SPACE_UNLIMITED' => FileInfo::SPACE_UNLIMITED];
});
