<?php
// TASK-002: In-Process-Fault-Backends (nur fuer die Probe registriert; keine Persistenz). Wegwerfcode.

use OCP\User\Backend\ABackend;

abstract class FixtureBackend extends ABackend {
	/** @return list<string> */
	abstract protected function all(): array;
	public function getBackendName(): string {
		return static::class;
	}
	public function deleteUser($uid) {
		return false;
	}
	public function getUsers($search = '', $limit = null, $offset = null) {
		return array_slice($this->all(), (int)$offset, $limit === null ? null : (int)$limit);
	}
	public function userExists($uid) {
		return in_array($uid, $this->all(), true);
	}
	public function getDisplayName($uid) {
		return $uid;
	}
	public function getDisplayNames($search = '', $limit = null, $offset = null) {
		$r = [];
		foreach ($this->getUsers($search, $limit, $offset) as $u) {
			$r[$u] = $u;
		}
		return $r;
	}
	public function hasUserListings() {
		return true;
	}
}

/** F1: Backend ohne Zaehlfaehigkeit (kein ICountUsersBackend) */
final class NoCountBackend extends FixtureBackend {
	protected function all(): array {
		return ['nc-a', 'nc-b', 'nc-c', 'nc-d', 'nc-e', 'nc-f', 'nc-g', 'nc-h', 'nc-i'];
	}
}

/** F2: liefert eine UID, die bereits im Database-Backend existiert */
final class DuplicateUidBackend extends FixtureBackend {
	protected function all(): array {
		return ['dup-x', 'l-active2'];
	}
}

/** F3: instabile Paginierung – Seiten ueberlappen (Offset wird um 1 verschoben) */
final class OverlappingPagesBackend extends FixtureBackend {
	protected function all(): array {
		return ['ov-01', 'ov-02', 'ov-03', 'ov-04', 'ov-05', 'ov-06', 'ov-07', 'ov-08', 'ov-09', 'ov-10', 'ov-11', 'ov-12'];
	}
	public function getUsers($search = '', $limit = null, $offset = null) {
		$o = max(0, (int)$offset - ($offset > 0 ? 1 : 0));
		return array_slice($this->all(), $o, $limit === null ? null : (int)$limit);
	}
}

/** F4: Backend-Ausfall auf Seite 2 */
final class FailingBackend extends FixtureBackend {
	private int $calls = 0;
	protected function all(): array {
		return ['fb-01', 'fb-02', 'fb-03', 'fb-04', 'fb-05', 'fb-06', 'fb-07', 'fb-08', 'fb-09', 'fb-10'];
	}
	public function getUsers($search = '', $limit = null, $offset = null) {
		if (++$this->calls === 2) {
			throw new \RuntimeException('simulierter Backend-Ausfall');
		}
		return parent::getUsers($search, $limit, $offset);
	}
}

/** F5: Aenderung waehrend Paginierung – nach Seite 1 wird ein bereits gelieferter Benutzer geloescht (Offset-Verschiebung) */
final class ChangingBackend extends FixtureBackend {
	private array $users = ['ch-01', 'ch-02', 'ch-03', 'ch-04', 'ch-05', 'ch-06', 'ch-07', 'ch-08', 'ch-09', 'ch-10'];
	private int $calls = 0;
	protected function all(): array {
		return $this->users;
	}
	public function getUsers($search = '', $limit = null, $offset = null) {
		$r = parent::getUsers($search, $limit, $offset);
		if (++$this->calls === 1) {
			array_shift($this->users); // ch-01 geloescht -> ch-08 rutscht auf Seite 1 und wird uebersprungen
		}
		return $r;
	}
}

/** F6: Backend liefert ungueltige Eintraege */
final class GarbageBackend extends FixtureBackend {
	protected function all(): array {
		return ['gb-01', 'gb-02'];
	}
	public function getUsers($search = '', $limit = null, $offset = null) {
		return $offset == 0 ? ['gb-01', '', null, 'gb-02'] : [];
	}
}
