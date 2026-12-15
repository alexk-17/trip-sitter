#!/bin/sh
set -eu

usage() {
    echo 'Usage: ./install.sh [--dry-run] [--target DIR]'
    echo 'Default: ~/.claude/skills and, if codex is on PATH, ${CODEX_HOME:-~/.codex}/skills'
    echo 'With --target, install only in DIR. Existing files must match.'
}

fail() {
    echo "install.sh: $*" >&2
    exit 1
}

dry_run=no
target=
while [ "$#" -gt 0 ]; do
    case $1 in
        --dry-run) dry_run=yes ;;
        --target)
            [ -z "$target" ] && [ -n "${2:-}" ] || fail 'expected one --target DIR'
            case $2 in -*) fail 'prefix relative paths beginning with - with ./' ;; esac
            target=$2
            shift
            ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
    shift
done

if [ -n "$target" ]; then
    set -- "$target"
else
    set -- "$HOME/.claude/skills"
    if command -v codex >/dev/null 2>&1; then
        set -- "$@" "${CODEX_HOME:-$HOME/.codex}/skills"
    fi
fi

src=$(CDPATH= cd -P "$(dirname "$0")" && pwd)/skills
for phase in check copy; do
    for root do
        for name in set-and-setting microdose trip ego-death bad-trip sitter integrate tilt; do
            file=$src/$name/SKILL.md
            dir=$root/$name
            dest=$dir/SKILL.md
            [ -r "$file" ] || fail "missing $file"
            for path in "$root" "$dir" "$dest"; do
                [ ! -L "$path" ] || fail "refusing symlink $path"
            done
            if [ -e "$dest" ]; then
                [ -f "$dest" ] && cmp -s "$file" "$dest" || fail "conflict at $dest"
                continue
            fi
            [ "$phase" = copy ] || continue
            printf '%s\n' "$dest"
            [ "$dry_run" = no ] || continue
            mkdir -p "$dir"
            (set -C; cat "$file" > "$dest")
        done
    done
done
