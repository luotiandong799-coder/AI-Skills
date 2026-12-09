#!/usr/bin/env bash
# HITL loop template: make the human's manual step replayable.
# Usage: HITL_TAG=DEBUG-a4f2 ./hitl-loop.template.sh "在手机 App 里点一次登录" "观察是否出现验证码"
# Output: every step is tagged, timestamps are logged, and cleanup is one grep.
set -euo pipefail

TAG="${HITL_TAG:-DEBUG-$(date +%s)}"
OUT="${HITL_OUT:-./hitl-${TAG}.log}"
: > "$OUT"

log() { printf '%s | %s\n' "$(date -Iseconds)" "$*" | tee -a "$OUT"; }

trap 'log "END tag=$TAG log=$OUT"; echo "cleanup: grep -v $TAG $OUT >/dev/null"' EXIT

log "BEGIN tag=$TAG"
for step in "$@"; do
  log "WAITING_FOR_HUMAN: $step"
  printf '完成后按 Enter 继续... '
  read -r _
  log "HUMAN_CONFIRMED: $step"
done
log "DONE: all manual steps confirmed"
