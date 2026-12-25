#!/usr/bin/env bash
# Install pan_self_learning on a clean Odoo 19, upgrade it from the previous
# release to this checkout, and run its tests. Fails on a non-zero exit, on
# any ERROR or CRITICAL log line, and when the database does not end up on
# the manifest's version. Only this module's tests run (--test-tags): core
# Odoo's own tests need a browser and tools the image lacks. Runs inside the
# odoo:19.0 image (see workflows/odoo.yml).
#
#   install_upgrade.sh <base checkout> <head checkout>
set -euo pipefail

BASE=$(realpath "$1")
HEAD=$(realpath "$2")
MODULE=pan_self_learning
DB_HOST=${DB_HOST:-db}
export PGHOST=$DB_HOST PGUSER=odoo PGPASSWORD=odoo
LOGS=${LOGS:-/tmp/odoo-ci-logs}
mkdir -p "$LOGS"

odoo_run() {  # odoo_run <log name> <addons dir> <odoo args...>
    local name=$1 addons=$2
    shift 2
    echo "::group::$name"
    set +e
    odoo --db_host="$DB_HOST" --db_user=odoo --db_password=odoo \
        --addons-path="$addons" --stop-after-init --log-level=test \
        --http-port=0 "$@" 2>&1 | tee "$LOGS/$name.log"
    local rc=${PIPESTATUS[0]}
    set -e
    echo "::endgroup::"
    if [ "$rc" -ne 0 ]; then
        echo "::error::$name: odoo exited with $rc"
        exit 1
    fi
    if grep -E '^[0-9-]+ [0-9:,]+ [0-9]+ (ERROR|CRITICAL) ' "$LOGS/$name.log"; then
        echo "::error::$name: ERROR or CRITICAL in the log (lines above)"
        exit 1
    fi
}

check_version() {  # check_version <db> <checkout>
    local want got
    want=$(python3 -c "import ast,sys; print(ast.literal_eval(open(sys.argv[1]).read())['version'])" \
        "$2/$MODULE/__manifest__.py")
    got=$(psql -d "$1" -tAc "SELECT state || ' ' || latest_version FROM ir_module_module WHERE name = '$MODULE'")
    if [ "$got" != "installed $want" ]; then
        echo "::error::$1: expected 'installed $want', database says '$got'"
        exit 1
    fi
    echo "$1: $MODULE installed at $want"
}

# 1. Upgrade: install the previous release, then -u to this checkout with tests.
dropdb --if-exists ci_upgrade
odoo_run base-install "$BASE" -d ci_upgrade -i "$MODULE"
check_version ci_upgrade "$BASE"
odoo_run upgrade "$HEAD" -d ci_upgrade -u "$MODULE" --test-tags=/$MODULE
check_version ci_upgrade "$HEAD"

# 2. Fresh install of this checkout with tests.
dropdb --if-exists ci_install
odoo_run install "$HEAD" -d ci_install -i "$MODULE" --test-tags=/$MODULE
check_version ci_install "$HEAD"
