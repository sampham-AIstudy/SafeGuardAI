#!/usr/bin/env bash
# Chạy từ gốc kho. Lệnh ngoài đặt trần cho cả nhóm tiến trình.
set -euo pipefail
umask 077
vat_lieu=/home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18
goi=$PWD/experiments/doc_lai_quy_uoc
may=$PWD/.local/exp005-probe
out=$vat_lieu/luot
(cd "$vat_lieu" && sha256sum -c "$goi/goi.sha256")
(cd "$may" && sha256sum -c "$goi/cpu.sha256")
mkdir "$out"
cd "$out"
date -u +%FT%T.%NZ > bat-dau
sock="$out/model.sock"
"$may/build/bin/llama-server" -m "$may/Qwen3-4B-Q4_K_M.gguf" \
  --offline --host "$sock" --no-warmup -ngl 0 -t 12 -tb 12 -c 4096 -np 1 \
  -kvu -b 512 -ub 512 -fa on --cache-ram 0 --no-context-shift -n 192 > server.log 2>&1 &
pid=$!
cleanup() {
  kill -TERM "$pid" 2>/dev/null || :
  wait "$pid" || :
}
trap cleanup EXIT
client=(curl -q --silent --show-error --fail-with-body --noproxy '*' --unix-socket "$sock")
until "${client[@]}" --max-time 1 http://localhost/health 2>/dev/null | python3 -c 'import json, sys; sys.exit(json.load(sys.stdin).get("status") != "ok")' 2>/dev/null; do
  kill -0 "$pid" 2>/dev/null || exit 1
  sleep 0.1
done
date -u +%FT%T.%NZ > san-sang
cat "/proc/$pid/stat" > cpu-san-sang
getconf CLK_TCK > hz
for n in {1..8}; do
  date -u +%FT%T.%NZ >> gui
  "${client[@]}" --header 'Content-Type: application/json' --data-binary "@$vat_lieu/q$n.json" \
    http://localhost/completion --output "raw$n.json"
  sha256sum "raw$n.json" >> dau-ra.sha256
  python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); assert isinstance(d["content"], str) and 0 < d["tokens_predicted"] <= 192 and not d["truncated"]' "raw$n.json"
done
cat "/proc/$pid/stat" > cpu-sau-doc
date -u +%FT%T.%NZ > ket-thuc-doc
