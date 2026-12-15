# bash cut/retry.sh <script> : runs each line of the script until it prints "ok" (max 12 tries, 75 s apart)
while IFS= read -r line; do [ -z "$line" ] && continue
  for i in $(seq 1 12); do out=$(bash -c "$line" 2>&1 | tail -1); echo "$(date +%H:%M) $out" | cut -c1-140; echo "$out" | grep -q " ok" && break; sleep 75; done
done < "$1"
