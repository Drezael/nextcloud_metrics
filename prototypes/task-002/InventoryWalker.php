<?php
// TASK-002: Prototyp des empfohlenen Inventarvertrags (DEC-028): Cursor (backendIndex, offset) je Backend,
// vollstaendiger Seitenlauf, Deduplizierung nach UID, Validierung jeder Seite, Abschluss nur mit Endmarker
// aller Backends und ohne Anomalie. Wegwerfcode.

use OCP\IUserManager;

final class InventoryResult {
	/** @var array<string, list<string>> uid => Backends, die die UID geliefert haben */
	public array $uidBackends = [];
	/** @var array<string, array> */
	public array $backends = [];
	/** @var list<string> */
	public array $anomalies = [];
	public bool $complete = false;

	public function uids(): array {
		$u = array_keys($this->uidBackends);
		sort($u, SORT_STRING);
		return array_map('strval', $u);
	}
	public function uniqueCount(): int {
		return count($this->uidBackends);
	}
	public function summary(): array {
		return [
			'complete' => $this->complete,
			'unique' => $this->uniqueCount(),
			'uids' => $this->uids(),
			'duplicates_across_backends' => array_keys(array_filter($this->uidBackends, fn ($b) => count(array_unique($b)) > 1)),
			'backends' => $this->backends,
			'anomalies' => $this->anomalies,
		];
	}
}

final class InventoryWalker {
	public function __construct(private IUserManager $um, private int $pageSize, private int $maxPagesPerBackend = 10000) {
	}

	public function walkAll(): InventoryResult {
		$r = new InventoryResult();
		$allEnded = true;
		foreach (array_values($this->um->getBackends()) as $i => $b) {
			$name = get_class($b);
			$offset = 0;
			$pages = 0;
			$seenInBackend = [];
			$ended = false;
			try {
				while ($pages < $this->maxPagesPerBackend) {
					$page = $b->getUsers('', $this->pageSize, $offset);
					$pages++;
					if (!is_array($page)) {
						$r->anomalies[] = "$name: Seite $pages kein Array";
						break;
					}
					$new = 0;
					foreach ($page as $uid) {
						if (!is_string($uid) || $uid === '') {
							$r->anomalies[] = "$name: ungueltiger UID-Eintrag auf Seite $pages";
							continue;
						}
						if (isset($seenInBackend[$uid])) {
							$r->anomalies[] = "$name: UID mehrfach im selben Backend (instabile Paginierung) '$uid'";
							continue;
						}
						$seenInBackend[$uid] = true;
						$r->uidBackends[$uid][] = $name;
						$new++;
					}
					if (count($page) > $this->pageSize) {
						$r->anomalies[] = "$name: Seite $pages groesser als Limit";
					}
					$offset += count($page);
					if (count($page) < $this->pageSize) {
						$ended = true; // Endmarker: kurze/leere Seite
						break;
					}
					if ($new === 0) {
						$r->anomalies[] = "$name: kein Fortschritt auf Seite $pages";
						break;
					}
				}
			} catch (\Throwable $e) {
				$r->anomalies[] = "$name: Ausnahme beim Abruf von Seite " . ($pages + 1) . ': ' . get_class($e);
			}
			$r->backends[] = ['index' => $i, 'class' => $name, 'pages' => $pages, 'uids' => count($seenInBackend), 'ended' => $ended];
			$allEnded = $allEnded && $ended;
		}
		// Abgleich: jede UID muss ueber IUserManager aufloesbar sein (sonst nicht "verfuegbar")
		foreach (array_keys($r->uidBackends) as $uid) {
			if ($this->um->get((string)$uid) === null) {
				$r->anomalies[] = "UID '$uid' nicht ueber IUserManager::get aufloesbar";
			}
		}
		// Duplikate ueber Backends: get() liefert nur das erste Backend -> Inventar markiert, nicht still zusammengefasst
		foreach ($r->uidBackends as $uid => $bs) {
			if (count(array_unique($bs)) > 1) {
				$r->anomalies[] = "UID '$uid' in mehreren Backends: " . implode(',', array_unique($bs));
			}
		}
		$r->complete = $allEnded && $r->anomalies === [];
		return $r;
	}
}
