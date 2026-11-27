<?php
// Gemeinsamer Bootstrap fuer alle Prototyp-Probes (TASK-001..004).
// Laedt Nextcloud im CLI-Kontext und schreibt Ergebnisse als JSON in die Datei aus NCM_OUT
// (stdout wird von lib/base.php im CLI-Kontext nicht zuverlaessig durchgereicht).
// Wegwerf-Prototyp: kein Produktcode, nicht in die App uebernehmen (03-vorgehensplan).

declare(strict_types=1);

$ncmOut = getenv('NCM_OUT') ?: '/tmp/ncm-probe-out.json';
$ncmResult = ['ok' => false, 'started_at' => gmdate('c')];

function ncm_emit(array $data): void {
	global $ncmOut;
	file_put_contents($ncmOut, json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_PARTIAL_OUTPUT_ON_ERROR) . "\n");
}

register_shutdown_function(function (): void {
	global $ncmResult;
	$err = error_get_last();
	if ($err !== null && in_array($err['type'], [E_ERROR, E_CORE_ERROR, E_COMPILE_ERROR, E_PARSE], true)) {
		$ncmResult['fatal'] = $err;
		ncm_emit($ncmResult);
	}
});

require_once '/var/www/html/lib/base.php';
// Apps laden wie occ/Web-Request (sonst fehlen z. B. das user_ldap-Backend und App-Registrierungen).
// Korrektur nach erstem TASK-002-Lauf (Harness-Defekt, kein Produktbefund).
$ncmAppManager = \OCP\Server::get(\OCP\App\IAppManager::class);
if (method_exists($ncmAppManager, 'loadApps')) {
	$ncmAppManager->loadApps();
} else {
	\OC_App::loadApps();
}

function ncm_version(): string {
	$v = \OCP\Server::get(\OCP\IConfig::class)->getSystemValueString('version', '');
	return $v;
}

/** Fuehrt $fn aus und schreibt Ergebnis bzw. Ausnahme. */
function ncm_run(callable $fn): void {
	global $ncmResult;
	try {
		$r = $fn();
		$ncmResult = array_merge($ncmResult, ['nextcloud' => ncm_version(), 'php' => PHP_VERSION], $r);
		if (!array_key_exists('ok', $r)) {
			$ncmResult['ok'] = true;
		}
	} catch (\Throwable $e) {
		$ncmResult['ok'] = false;
		$ncmResult['exception'] = get_class($e) . ': ' . $e->getMessage() . ' @ ' . basename($e->getFile()) . ':' . $e->getLine();
	}
	$ncmResult['finished_at'] = gmdate('c');
	ncm_emit($ncmResult);
}
