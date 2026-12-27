# Branching Convention — Context Pack

Adapted **GitFlow**: short-lived issue-named feature branches, PR-only integration,
squash merges for a linear `dev`, tagged releases on `main`. Sized for solo/small-team
development with CI gating, industrial enough to scale.

## Branch model

```
main     ──●──────────────────────────●────────  stable; every commit is a tagged release
            ↑ release/x.y.z PR          ↑ hotfix PR
dev      ──●───●───●───●───●───●───●───●───────  integration; all work lands here via PR
              ↑   ↑   ↑   ↑   ↑
feature/3-…   │   │   │   │   │
feature/9-… ──┘   │   │   │   │
feature/4-… ──────┘   │   │   │
feature/6-… ───────────┘   │   │
fix/…       ────────────────┘   │
                                └── (release/hotfix back-merge)
```

| Branch | From | Merges to | Lifetime | Purpose |
|---|---|---|---|---|
| `main` | — | — | forever | Production-ready history; tagged `vX.Y.Z` |
| `dev` | `main` | `main` (via `release/*`) | forever | Integration of all completed work |
| `feature/<issue>-<slug>` | `dev` | `dev` | ≤ 1 week | One issue's worth of work |
| `fix/<issue>-<slug>` | `dev` | `dev` | ≤ 3 days | Bug fix on unreleased work |
| `hotfix/<issue>-<slug>` | `main` | `main` **and** back-merge `dev` | ≤ 1 day | Urgent fix to a released version |
| `release/<version>` | `dev` | `main` | days | Stabilization, version bump, changelog |

## Rules

1. **No direct commits to `main` or `dev`.** Everything arrives via pull request.
2. **One PR = one issue.** The PR description must reference it: `Refs #<n>`.
   Note: GitHub only auto-closes an issue with `Closes #<n>` when merging into the
   *default* branch — when merging to `dev`, close the issue manually after merge.
3. **Squash merges only** into `dev` — one feature = one commit, history stays linear
   and revertable.
4. **Conventional Commits** everywhere:
   `type(scope): subject` — types `feat`, `fix`, `docs`, `test`, `ci`, `chore`, `refactor`;
   scopes `repo`, `schema`, `templates`, `capture`, `import`, `hub`.
5. **Branch names carry the issue number:** `feature/4-context-pack-schema`,
   `fix/12-adapter-drift`.
6. **CI must be green** before merge (`.github/workflows/ci.yml`).
7. **Branch from the latest `dev`** when starting work; resolve conflicts in the
   feature branch, never in `dev`.

## Reviews & protection (enable once in repo settings — manual)

- `main`: require PR + 1 approval + passing CI; block direct pushes.
- `dev`: require PR + passing CI.
- Enable "Automatically delete head branches" after merge.

## Release flow

1. Cut `release/x.y.z` from `dev` when a milestone is complete; bump versions, write
   the changelog, apply last fixes there.
2. PR `release/x.y.z` → `main`; squash-merge; tag `vx.y.z` on `main`.
3. Back-merge `main` → `dev` (PR, squash) so `dev` knows the release.

## Versioning

- The **envelope** (`pack_version`) follows semver; while `0.x`, minors may break.
- The **schema** is versioned independently (`$schema` URI, e.g. `v0.1`); additive
  changes bump minor, breaking changes bump major, and exporters must keep writing
  the previous major for at least two release cycles (whitepaper §5.2).
- Unknown top-level fields and unknown sections are **preserved verbatim and ignored**
  by readers — the forward-compatibility rule.
