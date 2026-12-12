#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
report=reports/current/static-analysis.md

run_check() {
    local title=$1 status=0
    shift
    printf '\n## %s\n\n```text\n$ %s\n' "$title" "$*" | tee -a "$report"
    if "$@" 2>&1 | tee -a "$report"; then
        status=0
    else
        status=$?
    fi
    printf '\n```\n\nКод возврата — **%s**\n' "$status" | tee -a "$report"
    return "$status"
}

check() {
    case "$1" in
        black)
            mkdir -p "$(dirname "$report")"
            {
                echo '# Статический анализ и тесты'
                echo
                printf 'Ревизия `%s` · %s · %s\n' "${GITHUB_SHA:-local}" "$(python --version)" "$(date -u '+%F %T UTC')"
                if [[ -n "${GITHUB_RUN_ID:-}" ]]; then
                    printf '\n[Запуск GitHub Actions](%s/%s/actions/runs/%s)\n' "$GITHUB_SERVER_URL" "$GITHUB_REPOSITORY" "$GITHUB_RUN_ID"
                fi
            } > "$report"
            run_check '1. Black' black --check --diff src tests vulture_whitelist.py
            ;;
        flake8)
            run_check '2. Flake8' flake8 src --extend-ignore=CCR001
            ;;
        complexity)
            run_check '3. Когнитивная сложность' flake8 src --select=CCR001 --max-cognitive-complexity=7
            ;;
        pyrefly)
            run_check '4. Pyrefly' pyrefly check
            ;;
        vulture)
            run_check '5. Vulture · src' vulture src vulture_whitelist.py
            run_check '5а. Vulture · src и tests' vulture src tests
            ;;
        bandit)
            run_check '6. Bandit · src' bandit -r src
            run_check '6а. Bandit · tests' bandit -r tests -c bandit-tests.yaml
            ;;
        pytest)
            run_check '7. Pytest' python -m pytest -q
            ;;
        *)
            echo "Неизвестная проверка: $1" >&2
            exit 2
            ;;
    esac
}

if [[ $# -eq 0 ]]; then
    for step in black flake8 complexity pyrefly vulture bandit pytest; do
        check "$step"
    done
else
    check "$1"
fi
