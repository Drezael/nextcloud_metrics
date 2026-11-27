#!/bin/bash
# TASK-001: Sparse-Checkout der gepflegten stabilen Nextcloud-Server-Tags fuer das API-Inventar.
# Reproduktion: bash fetch_sources.sh [ZIELVERZEICHNIS]
set -euo pipefail
TAGS=(v33.0.11 v34.0.6 v35.0.3)
DEST=${1:-$HOME/ncm-lab/src}
mkdir -p "$DEST"
for tag in "${TAGS[@]}"; do
  d="$DEST/server-$tag"
  if [ ! -d "$d/.git" ]; then
    git clone --quiet --filter=blob:none --no-checkout --depth 1 --branch "$tag" \
      https://github.com/nextcloud/server.git "$d"
    git -C "$d" sparse-checkout set --no-cone \
      /lib/public /lib/private/User /lib/private/Files/Node /lib/private/Files/Config \
      /lib/private/Files/Cache /lib/private/Lock /lib/private/Memcache /lib/private/AppConfig.php \
      /lib/private/AllConfig.php /lib/private/legacy /lib/private/Server.php /lib/private/Files/AppData \
      /lib/private/Files/SimpleFS /lib/private/Files/Filesystem.php /lib/private/Files/SetupManager.php \
      /lib/private/AppFramework/Middleware /lib/versioncheck.php /version.php /apps/provisioning_api/lib \
      /apps/user_ldap/lib /apps/settings/lib /config/config.sample.php /composer.json
    git -C "$d" checkout --quiet "$tag"
  fi
  echo "$tag $(git -C "$d" rev-parse HEAD)"
done
