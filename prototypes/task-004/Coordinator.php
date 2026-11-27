<?php
// TASK-004: Prototyp instanzweite Koordination (BLOCK-002). Wegwerfcode, kein Produktcode.
// Prinzip (DEC-020): kurze exklusive Sperre ueber ILockingProvider; Kontrollzustand in einem NICHT evictierbaren
// Speicher (Kandidaten: AppData mit A/B-Slots + SHA-256, oder IAppConfig); Generation, Claims mit Token/Lease,
// Commit-Fencing und Drain-Regel (DEC-029). Lange Arbeit ausserhalb der Sperre.

use OCP\Files\AppData\IAppDataFactory;
use OCP\Files\NotFoundException;
use OCP\IAppConfig;
use OCP\IConfig;
use OCP\Lock\ILockingProvider;
use OCP\Lock\LockedException;

interface ControlStore {
	public function read(): array;          // ['rev'=>int, 'state'=>array] ; wirft bei nicht lesbarem Zustand
	public function write(array $doc): void;
	public function name(): string;
}

/** Kandidat S2: AppData, zwei Slots A/B mit Revision und Pruefsumme (crash-sicher ohne atomares Rename). */
final class AppDataControlStore implements ControlStore {
	private const APP = 'ncm_proto';
	public function __construct(private IAppDataFactory $f) {
	}
	public function name(): string {
		return 'appdata-ab';
	}
	private function folder() {
		$ad = $this->f->get(self::APP);
		try {
			return $ad->getFolder('control');
		} catch (NotFoundException) {
			return $ad->newFolder('control');
		}
	}
	private function readSlot($folder, string $slot): ?array {
		try {
			$raw = $folder->getFile("control-$slot.json")->getContent();
		} catch (NotFoundException) {
			return null;
		}
		$d = json_decode($raw, true);
		if (!is_array($d) || !isset($d['rev'], $d['sha256'], $d['body'])) {
			return null; // Teilwrite/Beschaedigung
		}
		if (!hash_equals($d['sha256'], hash('sha256', $d['body']))) {
			return null;
		}
		return ['rev' => (int)$d['rev'], 'state' => json_decode($d['body'], true), 'slot' => $slot];
	}
	public function read(): array {
		$f = $this->folder();
		$a = $this->readSlot($f, 'a');
		$b = $this->readSlot($f, 'b');
		$best = null;
		foreach ([$a, $b] as $s) {
			if ($s !== null && ($best === null || $s['rev'] > $best['rev'])) {
				$best = $s;
			}
		}
		return $best ?? ['rev' => 0, 'state' => null, 'slot' => null];
	}
	public function write(array $doc): void {
		$f = $this->folder();
		$cur = $this->read();
		$target = ($cur['slot'] === 'a') ? 'b' : 'a'; // nie den gueltigen aktuellen Slot ueberschreiben
		$body = json_encode($doc['state']);
		$payload = json_encode(['rev' => $doc['rev'], 'sha256' => hash('sha256', $body), 'body' => $body]);
		if (getenv('FAULT_PARTIAL_WRITE') === '1') {
			$payload = substr($payload, 0, (int)(strlen($payload) / 2)); // simulierter Absturz mitten im Schreiben
		}
		try {
			$f->getFile("control-$target.json")->putContent($payload);
		} catch (NotFoundException) {
			$f->newFile("control-$target.json", $payload);
		}
	}
	public function wipe(): void {
		try {
			$this->f->get(self::APP)->getFolder('control')->delete();
		} catch (NotFoundException) {
		}
	}
}

/** Kandidat S1: IAppConfig (DB, nicht evictierbar); knotenlokalen Cache vor jedem Lesen verwerfen. */
final class AppConfigControlStore implements ControlStore {
	private const APP = 'ncm_proto';
	public function __construct(private IAppConfig $c) {
	}
	public function name(): string {
		return 'appconfig';
	}
	public function read(): array {
		$this->c->clearCache(true);
		$raw = $this->c->getValueString(self::APP, 'control', '', true);
		if ($raw === '') {
			return ['rev' => 0, 'state' => null];
		}
		$d = json_decode($raw, true);
		if (!is_array($d)) {
			throw new \RuntimeException('Kontrollzustand unlesbar');
		}
		return $d;
	}
	public function write(array $doc): void {
		$this->c->setValueString(self::APP, 'control', json_encode($doc), true);
	}
	public function wipe(): void {
		$this->c->deleteKey(self::APP, 'control');
	}
}

final class Coordinator {
	public const KEY = 'ncm_proto/coordination';

	public function __construct(
		private ILockingProvider $lp,
		private IConfig $config,
		private ControlStore $store,
		private int $leaseSec,
		private int $graceSec,
		private int $lockWaitMs = 3000,
	) {
	}

	/** Fail-closed-Pruefung: ohne gemeinsame, echte Sperre keine Aktualisierung (T-07). */
	public function safety(): array {
		if (!$this->config->getSystemValueBool('filelocking.enabled', true)) {
			return ['safe' => false, 'reason' => 'FILELOCKING_DISABLED'];
		}
		if ($this->lp instanceof \OC\Lock\NoopLockingProvider) { // Beleg im Prototyp; Produkt: nur Config-Pruefung (oeffentlich)
			return ['safe' => false, 'reason' => 'NOOP_LOCKING_PROVIDER'];
		}
		return ['safe' => true, 'provider' => get_class($this->lp)];
	}

	/** Kurze exklusive Sperre mit begrenztem Warten; Freigabe immer in finally. */
	public function locked(callable $fn) {
		$deadline = microtime(true) + $this->lockWaitMs / 1000;
		while (true) {
			try {
				$this->lp->acquireLock(self::KEY, ILockingProvider::LOCK_EXCLUSIVE, 'ncm coordination');
				break;
			} catch (LockedException $e) {
				if (microtime(true) >= $deadline) {
					return ['result' => 'BUSY_LOCK'];
				}
				usleep(random_int(5000, 25000));
			}
		}
		try {
			return $fn();
		} finally {
			$this->lp->releaseLock(self::KEY, ILockingProvider::LOCK_EXCLUSIVE);
		}
	}

	public function startOrJoin(string $mode, array $workIds, bool $skipSafety = false): array {
		if (!$skipSafety && !($s = $this->safety())['safe']) {
			return ['result' => 'BLOCKED', 'reason' => $s['reason']];
		}
		return $this->locked(function () use ($mode, $workIds) {
			$doc = $this->store->read();
			$st = $doc['state'];
			$now = time();
			if ($st !== null && $st['status'] === 'running') {
				if ($now <= $st['activityUntil']) {
					return ['result' => 'JOIN', 'generation' => $st['generation'], 'rev' => $doc['rev']];
				}
				// Lauf aufgegeben: neue Generation erst, wenn alle Claims sicher beendet (Drain)
				foreach ($st['work'] as $w) {
					if ($w['state'] === 'claimed' && $now <= $w['deadline'] + $this->graceSec) {
						return ['result' => 'BUSY_DRAIN', 'generation' => $st['generation']];
					}
				}
				$st['status'] = 'aborted';
			}
			$gen = bin2hex(random_bytes(16));
			$work = [];
			foreach ($workIds as $id) {
				$work[$id] = ['state' => 'pending', 'token' => null, 'deadline' => 0, 'claims' => 0];
			}
			$new = ['generation' => $gen, 'status' => 'running', 'mode' => $mode, 'startedAt' => $now,
				'activityUntil' => $now + $this->leaseSec, 'work' => $work, 'previous' => $st['generation'] ?? null,
				'previousStatus' => $st['status'] ?? null];
			$this->store->write(['rev' => $doc['rev'] + 1, 'state' => $new]);
			return ['result' => 'START', 'generation' => $gen, 'rev' => $doc['rev'] + 1];
		});
	}

	/** Atomarer Claim einer Arbeitseinheit; Ersatz abgelaufener Claims erst nach deadline + grace. */
	public function claim(string $gen, ?string $workId = null): array {
		return $this->locked(function () use ($gen, $workId) {
			$doc = $this->store->read();
			$st = $doc['state'];
			$now = time();
			if ($st === null || $st['generation'] !== $gen || $st['status'] !== 'running') {
				return ['result' => 'STALE_GENERATION'];
			}
			$ids = $workId !== null ? [$workId] : array_keys($st['work']);
			foreach ($ids as $id) {
				$w = $st['work'][$id] ?? null;
				if ($w === null) {
					continue;
				}
				$free = $w['state'] === 'pending'
					|| ($w['state'] === 'claimed' && $now > $w['deadline'] + $this->graceSec);
				if (!$free) {
					continue;
				}
				$token = bin2hex(random_bytes(16));
				$st['work'][$id] = ['state' => 'claimed', 'token' => $token, 'deadline' => $now + $this->leaseSec, 'claims' => $w['claims'] + 1];
				$st['activityUntil'] = max($st['activityUntil'], $now + $this->leaseSec);
				$this->store->write(['rev' => $doc['rev'] + 1, 'state' => $st]);
				return ['result' => 'CLAIMED', 'work' => $id, 'token' => $token, 'deadline' => $now + $this->leaseSec];
			}
			return ['result' => 'NO_FREE_WORK'];
		});
	}

	/** Commit mit Fencing: nur aktuelle Generation, passender Token, innerhalb der Lease. */
	public function commit(string $gen, string $workId, string $token): array {
		return $this->locked(function () use ($gen, $workId, $token) {
			$doc = $this->store->read();
			$st = $doc['state'];
			$now = time();
			if ($st === null || $st['generation'] !== $gen) {
				return ['result' => 'REJECTED_STALE_GENERATION'];
			}
			$w = $st['work'][$workId] ?? null;
			if ($w === null || $w['state'] !== 'claimed' || !hash_equals((string)$w['token'], $token)) {
				return ['result' => 'REJECTED_FOREIGN_OR_DONE'];
			}
			if ($now > $w['deadline']) {
				return ['result' => 'REJECTED_LEASE_EXPIRED'];
			}
			$st['work'][$workId]['state'] = 'done';
			if (count(array_filter($st['work'], fn ($x) => $x['state'] !== 'done')) === 0) {
				$st['status'] = 'succeeded';
			}
			$this->store->write(['rev' => $doc['rev'] + 1, 'state' => $st]);
			return ['result' => 'COMMITTED', 'rev' => $doc['rev'] + 1];
		});
	}

	public function read(): array {
		return $this->locked(fn () => $this->store->read());
	}
}
