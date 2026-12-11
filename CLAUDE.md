# odoo-self-learning

## Upgrades run next to live crons

CloudPepper runs `-u` while the old service and its crons keep running, and
crons cannot be paused (confirmed by CloudPepper, 30-11-2026). Odoo upgrades in
repeatable read, so a cron writing the same rows makes PostgreSQL abort the
upgrade. The host restarts on the new code anyway, over the old schema:
`column ... does not exist` on every request (Juffermans prod, 26-11-2026).

- Bump `version` in `__manifest__.py` on every change to a module. Without a
  higher version no host runs `-u`.
- New stored field with a default on a table a cron writes: create the column
  in a pre-migrate, `ALTER TABLE t ADD COLUMN IF NOT EXISTS c <type> DEFAULT <value>`.
  PostgreSQL does that without touching rows, and Odoo then skips its own fill.
- Rewriting rows of such a table (data migration, rename, new stored compute):
  deactivate the cron first, release, check the installed version, reactivate.
- Keep per-run cron state (last run, cursors) in its own table, not on the
  business table. Make crons idempotent: jobs that came due during the restart
  run once afterwards.
- After a release with a schema change, compare `latest_version` per instance
  with the manifest. A failed upgrade also shows in CloudPepper's notification
  center.

Full rule: vault `💻 Product/Odoo/Technical/Custom module conventies.md`.

## Branches and environments

Release route decided 1-12-2026 (vault `💻 Product/Infra/Release route per kind of project`):

- `main` is **staging**. Work in feature branches and open PRs against `main`. CloudPepper
  staging instances follow `main` and update on every push (auto-update and auto-upgrade on).
- Version branches (`19.0`, and `18.0`/`20.0` where they exist) are **production**. Update
  them only by promoting `main` into them; never commit to a version branch directly.
  Production instances do not auto-update.
- A customer in a freeze before go-live (Juffermans until 4-1-2027) gets a version-branch
  change on production only through a deliberate deploy.
- CloudPepper stores the branch and the deploy flags per instance, even though the addon
  has one id. A restore or refresh of staging turns the flags off: check them in the
  dashboard afterwards, one flag per call.
