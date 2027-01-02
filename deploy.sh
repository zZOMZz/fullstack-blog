#!/usr/bin/env bash
set -euo pipefail

TAG="${SSH_ORIGINAL_COMMAND:-${1:-}}"
if [[ ! "$TAG" =~ ^[0-9a-f]{40}$ ]]; then
  echo "拒绝执行：需要 40 位的提交编号" >&2
  exit 1
fi

cd /opt/blog
OLD_TAG=$(sed -n 's/^IMAGE_TAG=//p' .env)

switch_to() {
  sed -i "s/^IMAGE_TAG=.*/IMAGE_TAG=$1/" .env &&
    docker compose pull --quiet api web &&
    docker compose up -d --wait --wait-timeout 120
}

if switch_to "$TAG"; then
  echo "部署成功：$TAG"
else
  echo "部署失败，退回 $OLD_TAG" >&2
  switch_to "$OLD_TAG"
  exit 1
fi