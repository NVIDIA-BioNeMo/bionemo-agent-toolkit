#!/usr/bin/env bash
# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
# Upstream: NVIDIA-BioNeMo/Proteina-Complexa@6a4ec481bd0aec0b91511958f429c8486685ec44
# Source: .claude/skills/_shared/scripts/preflight.sh
# Local preflight for Complexa. Ask before probing a machine or writing a report.
# Usage: preflight.sh [--quiet] [--env-file NAME] [--out FILE.json]
# Output: private readiness summary in the working directory or ./complexa_setup.
# The summary excludes identifying paths, driver versions and machine names.
# Exit codes: 0 on success, nonzero if input or output validation fails.
set -euo pipefail
umask 077

command -v python3 >/dev/null 2>&1 || { echo "python3 is required" >&2; exit 2; }

QUIET=0; OUT="./preflight.json"; ENV_FILE=""
while [[ $# -gt 0 ]]; do
    case "$1" in
        --quiet) QUIET=1; shift ;;
        --env-file)
            [[ -n "${2:-}" && "$2" != */* && "$2" != -* && -z "$ENV_FILE" ]] || {
                echo "Select one configuration filename in this checkout" >&2; exit 2;
            }
            ENV_FILE="$2"; shift 2 ;;
        --out)
            [[ -n "${2:-}" ]] || { echo "Missing output filename" >&2; exit 2; }
            OUT="$2"; shift 2 ;;
        --help|-h) printf '%s\n' 'Usage: bash preflight.sh [--quiet] [--env-file NAME] [--out PATH] [--help]'; exit 0 ;;
        *) echo "Unknown flag: $1" >&2; exit 2 ;;
    esac
done

OUT="${OUT#./}"
if [[ ! "$OUT" =~ ^(complexa_setup/)?[a-zA-Z0-9_][a-zA-Z0-9_.-]*\.json$ ]]; then
    echo "Choose a JSON filename here or under ./complexa_setup" >&2
    exit 2
fi
if [[ -e "$OUT" || -L "$OUT" || ( "$OUT" == */* && -L complexa_setup ) ]]; then
    echo "Refusing an existing output or symlink" >&2
    exit 2
fi

json_str() {
    python3 -I -c 'import json,sys; sys.stdout.write(json.dumps(sys.argv[1]))' "$1"
}

# Parse the checkout's dotenv as data; never execute its contents. Only the
# allowlisted environment keys below are returned. ${NAME} references expand
# against other allowlisted values, HOME or PWD, without a shell.
ENV_LOADED=false
declare -A V=()
if [[ -n "$ENV_FILE" ]]; then
    # Only an explicitly selected regular file in the working directory is eligible.
    ENV_LOADED=true
    DUMP=$(python3 -I - "$ENV_FILE" <<'DOTENV_PY'
import os
import re
import shlex
import stat
import sys
from pathlib import Path

requested = (
    "LOCAL_CODE_PATH", "LOCAL_DATA_PATH", "CKPT_PATH", "LOCAL_CHECKPOINT_PATH",
    "COMPLEXA_RUNTIME", "FOLDSEEK_EXEC", "MMSEQS_EXEC", "DSSP_EXEC", "HBPLUS_EXEC",
    "SC_EXEC", "RF3_EXEC_PATH", "AF2_DIR", "ESM_DIR", "RF3_CKPT_PATH",
)
assignment = re.compile(r"(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\Z")
reference = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")
values = {}
try:
    fd = os.open(sys.argv[1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, encoding="utf-8") as config:
        if not stat.S_ISREG(os.fstat(config.fileno()).st_mode):
            raise SystemExit("Expected a regular configuration file")
        text = config.read(65537)
        if len(text) > 65536:
            raise SystemExit("Configuration file exceeds the size limit")
except (OSError, UnicodeError):
    raise SystemExit("Cannot read the selected configuration file") from None
for raw_line in text.splitlines():
    match = assignment.fullmatch(raw_line.strip())
    if match is None or match.group(1) not in requested:
        continue
    key, raw_value = match.groups()
    lexer = shlex.shlex(raw_value, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = "#"
    try:
        tokens = list(lexer)
    except ValueError:
        continue
    if len(tokens) == 1:
        values[key] = tokens[0]
    elif not tokens:
        values[key] = ""


def lookup(match):
    key = match.group(1)
    if key in values:
        return values[key]
    if key in requested:
        return os.environ.get(key, match.group(0))
    if key == "HOME":
        return os.environ.get("HOME", match.group(0))
    if key == "PWD":
        return str(Path.cwd())
    return match.group(0)


def resolve(value):
    for _ in range(len(values) + 1):
        if len(value) > 4096:
            raise SystemExit("Configuration path exceeds the size limit")
        expanded = reference.sub(lookup, value)
        if expanded == value:
            break
        value = expanded
    return value


for key in requested:
    value = resolve(values.get(key, ""))
    if "\t" not in value and "\n" not in value and "\r" not in value:
        print(f"{key}\t{value}")
DOTENV_PY
    ) || { echo "Cannot read the Complexa dotenv as data" >&2; exit 2; }
    while IFS=$'\t' read -r k v; do [[ -n "$k" ]] && V["$k"]="$v"; done <<<"$DUMP"
fi
# Fall through to live env for any unset keys
for k in LOCAL_CODE_PATH LOCAL_DATA_PATH CKPT_PATH LOCAL_CHECKPOINT_PATH \
         COMPLEXA_RUNTIME FOLDSEEK_EXEC MMSEQS_EXEC DSSP_EXEC HBPLUS_EXEC \
         SC_EXEC RF3_EXEC_PATH AF2_DIR ESM_DIR RF3_CKPT_PATH; do
    [[ -z "${V[$k]:-}" ]] && V["$k"]="${!k-}"
done

# Resolve CKPT_PATH: explicit -> LOCAL_CHECKPOINT_PATH -> $LOCAL_CODE_PATH/ckpts
if [[ -z "${V[CKPT_PATH]:-}" ]]; then
    if   [[ -n "${V[LOCAL_CHECKPOINT_PATH]:-}" ]]; then V[CKPT_PATH]="${V[LOCAL_CHECKPOINT_PATH]}"
    elif [[ -n "${V[LOCAL_CODE_PATH]:-}"       ]]; then V[CKPT_PATH]="${V[LOCAL_CODE_PATH]}/ckpts"
    fi
fi

MISSING=()
for req in LOCAL_CODE_PATH LOCAL_DATA_PATH CKPT_PATH; do
    [[ -z "${V[$req]:-}" ]] && MISSING+=("$req")
done

# Request only the capacity needed for readiness, never a full device listing.
GPU_JSON='{"available":false}'
if command -v nvidia-smi >/dev/null 2>&1; then
    VRAM_MIB=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits 2>/dev/null | head -n 1 || true)
    if [[ "$VRAM_MIB" =~ ^[0-9]{1,9}$ ]]; then
        GPU_JSON=$(printf '{"available":true,"vram_gb":%s}' "$(( 10#$VRAM_MIB / 1024 ))")
    fi
fi

# ---- Disk ----
DISK_FREE="null"; DISK_TARGET="${V[CKPT_PATH]:-}"
if [[ -n "$DISK_TARGET" ]]; then
    DP="$DISK_TARGET"; [[ ! -d "$DP" ]] && DP="$(dirname -- "$DP" 2>/dev/null || echo /)"
    if [[ -d "$DP" ]]; then
        FREE_KB=$(df -P -k -- "$DP" 2>/dev/null | awk 'NR==2{print $4}')
        [[ -n "${FREE_KB:-}" ]] && DISK_FREE=$(( FREE_KB / 1024 / 1024 ))
    fi
fi
DISK_JSON=$(printf '{"free_gb":%s}' "$DISK_FREE")

# ---- Checkpoints ----
CKPT_ITEMS=()
for name in complexa.ckpt complexa_ae.ckpt complexa_ligand.ckpt complexa_ligand_ae.ckpt complexa_ame.ckpt complexa_ame_ae.ckpt; do
    ex=false
    if [[ -n "${V[CKPT_PATH]:-}" && -f "${V[CKPT_PATH]%/}/$name" ]]; then ex=true; fi
    CKPT_ITEMS+=("$(json_str "$name"):{\"exists\":$ex}")
done
CKPT_JSON="{$(IFS=,; echo "${CKPT_ITEMS[*]}")}"

# ---- Tools ----
TOOL_ITEMS=()
for entry in "foldseek=${V[FOLDSEEK_EXEC]:-}" "mmseqs=${V[MMSEQS_EXEC]:-}" \
             "dssp=${V[DSSP_EXEC]:-}"         "hbplus=${V[HBPLUS_EXEC]:-}" \
             "sc=${V[SC_EXEC]:-}"             "rf3=${V[RF3_EXEC_PATH]:-}"; do
    k="${entry%%=*}"; p="${entry#*=}"; ex=false
    [[ -n "$p" && ( -x "$p" || -f "$p" ) ]] && ex=true
    TOOL_ITEMS+=("$(json_str "$k"):{\"exists\":$ex}")
done
TOOLS_JSON="{$(IFS=,; echo "${TOOL_ITEMS[*]}")}"

# ---- Community models ----
cm() {
    local key="$1" path="$2" present=false
    if [[ -n "$path" && -e "$path" ]]; then present=true; fi
    printf '%s:{"exists":%s}' "$(json_str "$key")" "$present"
}
COMMUNITY_JSON="{$(cm AF2_DIR "${V[AF2_DIR]:-}"),$(cm ESM_DIR "${V[ESM_DIR]:-}"),$(cm RF3_CKPT_PATH "${V[RF3_CKPT_PATH]:-}")}"

# ---- Env summary ----
MISS_JSON="[]"
if [[ ${#MISSING[@]} -gt 0 ]]; then
    parts=(); for m in "${MISSING[@]}"; do parts+=("$(json_str "$m")"); done
    MISS_JSON="[$(IFS=,; echo "${parts[*]}")]"
fi
ENV_JSON=$(printf '{".env_loaded":%s,"missing_required":%s}' "$ENV_LOADED" "$MISS_JSON")
DOC=$(printf '{"gpu":%s,"disk":%s,"checkpoints":%s,"tools":%s,"env":%s,"community_models":%s}' \
    "$GPU_JSON" "$DISK_JSON" "$CKPT_JSON" "$TOOLS_JSON" "$ENV_JSON" "$COMMUNITY_JSON")

# Pin the parent directory before creating the new file. Never follow an output link.
printf '%s\n' "$DOC" | python3 -I -c '
import json
import os
import sys
from pathlib import Path

out = Path(sys.argv[1])
doc = json.load(sys.stdin)
try:
    directory = os.open(out.parent, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        fd = os.open(out.name, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600, dir_fd=directory)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(doc, stream, indent=2)
            stream.write("\n")
    finally:
        os.close(directory)
except OSError:
    raise SystemExit("Cannot create a new private report in the selected directory")
' "$OUT"
if [[ "$QUIET" != "1" ]]; then printf '%s\n' "$DOC"; fi
