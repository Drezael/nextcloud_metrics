<?php
// TASK-002: Prototyp Benutzerinventar (BLOCK-003). Wegwerfcode, kein Produktcode.
// MODE=real   : Strategien E1 (IUserManager::search-Paging), E2 (Backend-Cursor-Paging), E3 (callForAllUsers),
//               Count-APIs und Status je UID gegen die realen Backends der Instanz.
// MODE=faults : zusaetzliche In-Process-Fault-Backends (nur in diesem Prozess registriert, nichts persistent).
// Keine Quota-/Ordnerzugriffe, kein getUserFolder.
require_once __DIR__ . '/../lib/boot.php';
require_once __DIR__ . '/FaultBackends.php';
require_once __DIR__ . '/InventoryWalker.php';

use OCP\IUser;
use OCP\IUserManager;
use OCP\Server;

ncm_run(function (): array {
	$mode = getenv('MODE') ?: 'real';
	$page = (int)(getenv('PAGE') ?: 7);
	$um = Server::get(IUserManager::class);
	$res = ['mode' => $mode, 'page_size' => $page];

	if ($mode === 'faults') {
		$scenarios = [
			'F1_no_count_support' => [new NoCountBackend()],
			'F2_duplicate_uid_across_backends' => [new DuplicateUidBackend()],
			'F3_unstable_overlapping_pages' => [new OverlappingPagesBackend()],
			'F4_backend_failure_page2' => [new FailingBackend()],
			'F5_change_during_paging' => [new ChangingBackend()],
			'F6_non_string_entries' => [new GarbageBackend()],
		];
		foreach ($scenarios as $name => $extra) {
			foreach ($extra as $b) {
				$um->registerBackend($b);
			}
			$walker = new InventoryWalker($um, $page);
			$inv = $walker->walkAll();
			// Verifikationslauf: zweiter vollstaendiger Seitenlauf; abweichende UID-Menge => Inventar unvollstaendig
			$inv2 = (new InventoryWalker($um, $page))->walkAll();
			$counts = $um->countUsers();
			$total = $um->countUsersTotal();
			$res['scenarios'][$name] = [
				'walker' => array_diff_key($inv->summary(), ['uids' => 1]),
				'scenario_uids' => array_values(array_filter($inv->uids(), fn ($u) => !str_starts_with($u, 'l-') && !str_starts_with($u, 'q-') && !str_starts_with($u, 'ldap-') && $u !== 'admin')),
				'verification_pass_equal' => ($inv->uids() === $inv2->uids()),
				'accepted_as_complete' => $inv->complete && $inv2->complete && $inv->uids() === $inv2->uids(),
				'countUsers' => $counts,
				'countUsersTotal' => $total,
				'count_equals_unique' => ($total === $inv->uniqueCount()),
			];
			foreach ($extra as $b) {
				$um->removeBackend($b);
			}
		}
		return $res;
	}

	// --- reale Backends ---
	$res['backends'] = array_map(fn ($b) => get_class($b) . (method_exists($b, 'getBackendName') ? ' (' . $b->getBackendName() . ')' : ''), $um->getBackends());

	// E2: Cursor-Paging je Backend (Prototyp des empfohlenen Inventarvertrags)
	$t = microtime(true);
	$walker = new InventoryWalker($um, $page);
	$inv = $walker->walkAll();
	$res['E2_backend_cursor'] = $inv->summary() + ['ms' => (int)((microtime(true) - $t) * 1000)];
	$inv2 = (new InventoryWalker($um, $page))->walkAll();
	$res['E2_verification_pass_equal'] = ($inv->uids() === $inv2->uids());

	// Status je UID ueber IUserManager::get (Backend-Aufloesung, enabled, lastLogin)
	$rows = [];
	foreach ($inv->uids() as $uid) {
		$u = $um->get($uid);
		$rows[$uid] = $u === null ? ['resolved' => false] : [
			'resolved' => true,
			'backend' => $u->getBackendClassName(),
			'enabled' => $u->isEnabled(),
			'lastLogin' => $u->getLastLogin(),
			'displayName' => $u->getDisplayName(),
		];
	}
	$res['E2_rows'] = $rows;

	// E1: IUserManager::search('', limit, offset)
	$t = microtime(true);
	$seen = [];
	$dupe = 0;
	$pages = 0;
	for ($off = 0; $pages < 200; $off += $page) {
		$batch = $um->search('', $page, $off);
		$pages++;
		if (count($batch) === 0) {
			break;
		}
		foreach ($batch as $uid => $u) {
			if (isset($seen[$uid])) {
				$dupe++;
			}
			$seen[$uid] = true;
		}
	}
	$res['E1_search_paging'] = ['unique' => count($seen), 'duplicates_across_pages' => $dupe, 'pages' => $pages,
		'missing_vs_E2' => array_values(array_diff($inv->uids(), array_keys($seen))),
		'ms' => (int)((microtime(true) - $t) * 1000)];

	// E3: callForAllUsers
	$t = microtime(true);
	$e3 = [];
	$um->callForAllUsers(function (IUser $u) use (&$e3) {
		$e3[$u->getUID()] = ($e3[$u->getUID()] ?? 0) + 1;
	});
	$res['E3_callForAllUsers'] = ['unique' => count($e3), 'multi_reported' => array_keys(array_filter($e3, fn ($n) => $n > 1)),
		'missing_vs_E2' => array_values(array_diff($inv->uids(), array_keys($e3))),
		'ms' => (int)((microtime(true) - $t) * 1000)];

	// Count-APIs
	$res['countUsers'] = $um->countUsers();
	$res['countUsersTotal'] = $um->countUsersTotal();
	$res['countDisabledUsers'] = $um->countDisabledUsers();
	$res['getDisabledUsers'] = array_map(fn ($u) => $u->getUID(), $um->getDisabledUsers());
	$res['count_equals_unique'] = ($res['countUsersTotal'] === $inv->uniqueCount());
	return $res;
});
