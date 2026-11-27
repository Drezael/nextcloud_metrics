#!/bin/bash
# Prueft, ob die offiziellen Docker-Images fuer die gepflegten Tags existieren, und zieht sie.
for v in 33.0.11 34.0.6 35.0.3; do
  code=$(curl -s -o /dev/null -w "%{http_code}" "https://hub.docker.com/v2/repositories/library/nextcloud/tags/${v}-apache")
  echo "nextcloud:${v}-apache hub=$code"
done
for img in nextcloud:33.0.11-apache nextcloud:34.0.6-apache nextcloud:35.0.3-apache mariadb:11.4 redis:7.4-alpine osixia/openldap:1.5.0; do
  docker pull -q "$img" && docker image inspect --format '{{.RepoTags}} {{.Id}}' "$img"
done
