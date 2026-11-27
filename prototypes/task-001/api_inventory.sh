#!/bin/bash
# TASK-001: API-Inventar je gepflegtem Tag (statische Pruefung der Signaturen im getaggten Quellcode).
# Reproduktion: bash api_inventory.sh [QUELLVERZEICHNIS] > api-inventory.txt
set -uo pipefail
SRC=${1:-$HOME/ncm-lab/src}
TAGS=(v33.0.11 v34.0.6 v35.0.3)

sig() { # file pattern
  local f=$1 p=$2
  for tag in "${TAGS[@]}"; do
    local path="$SRC/server-$tag/$f"
    if [ -f "$path" ]; then
      local hit
      hit=$(grep -nE "$p" "$path" | head -3 | sed -E 's/^[[:space:]]+//; s/[[:space:]]+/ /g' | tr '\n' ' ')
      echo "  $tag: ${hit:-<nicht vorhanden>}"
    else
      echo "  $tag: <Datei fehlt: $f>"
    fi
  done
}
since() { # file pattern -> @since annotation right before
  for tag in "${TAGS[@]}"; do
    local path="$SRC/server-$tag/$f"
  done
}
section() { echo; echo "## $1"; }
item() { echo "- $1 ($2)"; sig "$2" "$3"; }

echo "# API-Inventar (automatisch erzeugt $(date -u +%Y-%m-%dT%H:%MZ))"
for tag in "${TAGS[@]}"; do
  echo "- $tag commit $(git -C "$SRC/server-$tag" rev-parse HEAD) version.php: $(grep -E 'OC_VersionString' "$SRC/server-$tag/version.php" | tr -d ' \n')"
done

section "PHP-Versionsgrenzen (lib/versioncheck.php)"
item "PHP Mindestversion" lib/versioncheck.php "PHP_VERSION_ID < [0-9]+"
item "PHP Hoechstversion" lib/versioncheck.php "PHP_VERSION_ID >= [0-9]+"

section "IUser"
item "getQuota" lib/public/IUser.php "function getQuota\("
item "getQuotaBytes" lib/public/IUser.php "function getQuotaBytes\("
item "isEnabled" lib/public/IUser.php "function isEnabled\("
item "getLastLogin" lib/public/IUser.php "function getLastLogin\("
item "getFirstLogin" lib/public/IUser.php "function getFirstLogin\("
item "getBackendClassName" lib/public/IUser.php "function getBackendClassName\("
item "getHome" lib/public/IUser.php "function getHome\("

section "IUserManager"
item "callForAllUsers" lib/public/IUserManager.php "function callForAllUsers\("
item "callForSeenUsers" lib/public/IUserManager.php "function callForSeenUsers\("
item "search" lib/public/IUserManager.php "function search\("
item "countUsers" lib/public/IUserManager.php "function countUsers\("
item "countUsersTotal" lib/public/IUserManager.php "function countUsersTotal\("
item "getBackends" lib/public/IUserManager.php "function getBackends\("
item "getDisabledUsers" lib/public/IUserManager.php "function getDisabledUsers\("
item "getSeenUsers" lib/public/IUserManager.php "function getSeenUsers\("
item "getExistingUser" lib/public/IUserManager.php "function getExistingUser\("
item "get" lib/public/IUserManager.php "public function get\("
item "userExists" lib/public/IUserManager.php "function userExists\("

section "User-Backend-Faehigkeiten"
item "ICountUsersBackend" lib/public/User/Backend/ICountUsersBackend.php "function countUsers"
item "ILimitAwareCountUsersBackend" lib/public/User/Backend/ILimitAwareCountUsersBackend.php "function countUsers"
item "UserInterface::getUsers" lib/public/UserInterface.php "function getUsers\("
item "IProvideEnabledStateBackend" lib/public/User/Backend/IProvideEnabledStateBackend.php "function getDisabledUserList"

section "Mount-Cache / Dateicache-Lesezugriff ohne Setup"
item "IUserMountCache::getMountsForUser" lib/public/Files/Config/IUserMountCache.php "function getMountsForUser\("
item "IUserMountCache::getMountsInPath" lib/public/Files/Config/IUserMountCache.php "function getMountsInPath\("
item "ICachedMountInfo::getStorageId" lib/public/Files/Config/ICachedMountInfo.php "function getStorageId\("
item "ICachedMountInfo::getRootId" lib/public/Files/Config/ICachedMountInfo.php "function getRootId\("
item "ICachedMountInfo::getMountProvider" lib/public/Files/Config/ICachedMountInfo.php "function getMountProvider\("
item "IFileAccess::getByPathInStorage" lib/public/Files/Cache/IFileAccess.php "function getByPathInStorage\("
item "IFileAccess::getByFileIdInStorage" lib/public/Files/Cache/IFileAccess.php "function getByFileIdInStorage\("
item "IFileAccess::getByFileId" lib/public/Files/Cache/IFileAccess.php "function getByFileId\("
item "IRootFolder::getUserFolder" lib/public/Files/IRootFolder.php "function getUserFolder\("

section "Cache"
item "ICacheFactory::isAvailable" lib/public/ICacheFactory.php "function isAvailable\("
item "ICacheFactory::isLocalCacheAvailable" lib/public/ICacheFactory.php "function isLocalCacheAvailable\("
item "ICacheFactory::createDistributed" lib/public/ICacheFactory.php "function createDistributed\("
item "ICacheFactory::createLocking" lib/public/ICacheFactory.php "function createLocking\("
item "IMemcache::add" lib/public/IMemcache.php "function add\("
item "IMemcache::cas" lib/public/IMemcache.php "function cas\("
item "IMemcache::cad" lib/public/IMemcache.php "function cad\("
item "IMemcache::inc" lib/public/IMemcache.php "function inc\("
item "IMemcacheTTL::setTTL" lib/public/IMemcacheTTL.php "function setTTL\("

section "Locking"
item "ILockingProvider::acquireLock" lib/public/Lock/ILockingProvider.php "function acquireLock\("
item "ILockingProvider::releaseLock" lib/public/Lock/ILockingProvider.php "function releaseLock\("
item "ILockingProvider::isLocked" lib/public/Lock/ILockingProvider.php "function isLocked\("
item "ILockingProvider::changeLock" lib/public/Lock/ILockingProvider.php "function changeLock\("
item "LockedException" lib/public/Lock/LockedException.php "class LockedException"
item "DBLockingProvider TTL" lib/private/Lock/DBLockingProvider.php "ttl"
item "Auswahl Locking-Provider (Server.php)" lib/private/Server.php "NoopLockingProvider|DBLockingProvider|MemcacheLockingProvider"

section "AppData / AppConfig"
item "IAppData::getFolder" lib/public/Files/IAppData.php "function getFolder\("
item "IAppData::newFolder" lib/public/Files/IAppData.php "function newFolder\("
item "ISimpleFile::putContent" lib/public/Files/SimpleFS/ISimpleFile.php "function putContent\("
item "ISimpleFile::getContent" lib/public/Files/SimpleFS/ISimpleFile.php "function getContent\("
item "ISimpleFile::getETag" lib/public/Files/SimpleFS/ISimpleFile.php "function getETag\("
item "ISimpleFile::move" lib/public/Files/SimpleFS/ISimpleFile.php "function move\("
item "IAppConfig::clearCache" lib/public/IAppConfig.php "function clearCache\("
item "IAppConfig::setValueString" lib/public/IAppConfig.php "function setValueString\("
item "IAppConfig::getValueString" lib/public/IAppConfig.php "function getValueString\("

section "Middleware / Controller-Attribute"
item "NoAdminRequired-Attribut" lib/public/AppFramework/Http/Attribute/NoAdminRequired.php "class NoAdminRequired"
item "AuthorizedAdminSetting-Attribut" lib/public/AppFramework/Http/Attribute/AuthorizedAdminSetting.php "class AuthorizedAdminSetting"
item "UseSession-Attribut" lib/public/AppFramework/Http/Attribute/UseSession.php "class UseSession"
item "SecurityMiddleware isAdminUser" lib/private/AppFramework/Middleware/Security/SecurityMiddleware.php "isAdminUser|NotAdminException"
item "SessionMiddleware close" lib/private/AppFramework/Middleware/SessionMiddleware.php "session->close|UseSession"

section "Wie Nextcloud selbst den Quota-Verbrauch liest (provisioning_api fillStorageInfo)"
for tag in "${TAGS[@]}"; do
  f="$SRC/server-$tag/apps/provisioning_api/lib/Controller/AUserDataOCSController.php"
  n=$(grep -n "function fillStorageInfo" "$f" | cut -d: -f1)
  echo "### $tag ($f:$n)"
  echo '```php'
  sed -n "${n},$((n+55))p" "$f"
  echo '```'
done
