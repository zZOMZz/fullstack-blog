#!/usr/bin/env bash
set -euo pipefail

TAG="${SSH_ORIGINAL_COMMAND:-${1:-}}"
if [[ ! "$TAG" =~ ^[0-9a-f]{40}$ ]]; then
  echo "拒绝执行：需要 40 位的提交编号" >&2
  exit 1
fi
if [[ "$(id -un)" != deploy ]]; then
  echo "拒绝执行：请用 deploy 用户运行" >&2
  exit 1
fi

exec 9> "$HOME/deploy.lock"
flock -n 9 || {
  echo "另一个部署正在进行，没有做任何改动" >&2
  exit 1
}

cd /opt/blog
OLD_TAG=$(sed -n 's/^IMAGE_TAG=//p' .env)

on_main() { git merge-base --is-ancestor "$TAG" origin/main 2>/dev/null; }
for i in 1 2 3 4 5 6; do
  if on_main; then break; fi
  echo "从 GitHub 取配置，第 $i 次"
  if timeout 20 git fetch --quiet origin main; then break; fi
done
if ! on_main; then
  echo "没有做任何改动：连不上 GitHub，或 $TAG 不在 main 上" >&2
  exit 1
fi

switch_to() {
  git checkout --quiet --force --detach "$1" &&
    sed -i "s/^IMAGE_TAG=.*/IMAGE_TAG=$1/" .env &&
    echo "下载镜像 $1" &&
    timeout 600 docker compose pull --quiet api web &&
    echo "启动，等待健康检查" &&
    docker compose up -d --wait --wait-timeout 120 &&
    docker compose exec -T nginx nginx -tq &&
    docker compose exec -T nginx nginx -s reload
}

if switch_to "$TAG"; then
  echo "部署成功：$TAG"
else
  echo "部署失败，退回 $OLD_TAG" >&2
  switch_to "$OLD_TAG"
  exit 1
fi