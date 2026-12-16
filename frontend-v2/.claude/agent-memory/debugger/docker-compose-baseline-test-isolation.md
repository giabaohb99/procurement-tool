---
name: docker-compose-baseline-test-isolation
description: How to run backend pytest against a HEAD worktree baseline without disturbing the live api container's mounted working tree
metadata:
  type: project
---

To compare test failures on the live working tree vs a clean HEAD baseline
(e.g. deciding which pytest failures are caused by uncommitted work vs
pre-existing), `docker compose run --rm --no-deps -v /tmp/pt-head/backend:/app
api ...` does **NOT** work — CLI `-v` flags do not override a volume already
declared for the same target (`/app`) in `docker-compose.yml`'s `api` service;
the container silently keeps mounting the real `./backend` (confirmed by
`grep`-ing file contents inside the container — they matched the live tree,
not the worktree).

**Working technique**: create a throwaway compose override file that
redefines the `api` service's `volumes` key (compose replaces list entries by
target across merged files), then run through both files:

```bash
git worktree add /tmp/pt-head HEAD   # clean baseline checkout

cat > /tmp/compose-head-override.yml <<'EOF'
services:
  api:
    volumes:
      - /tmp/pt-head/backend:/app
      - /tmp/pt-head/test:/app/test
      - /tmp/pt-head/frontend-v2/src:/app/fe-src:ro   # only if test_dong_bo_giao_dien_v2.py is in scope
EOF

docker compose -f docker-compose.yml -f /tmp/compose-head-override.yml \
  run --rm --no-deps api sh -c "pip install -q pytest && python -m pytest ... -q"

git worktree remove /tmp/pt-head --force
```

**Why it matters**: don't just diff pass/fail counts between the two runs —
some invariant tests scan the *whole codebase* (e.g.
`test_pham_vi_luat_bat_bien.py` bb3/bb4, `test_pham_vi_duong_vong.py` a1) and
can fail on BOTH HEAD and working tree simultaneously for *different reasons*
(a pre-existing undeclared item plus a newly-introduced one). Compare the
`AssertionError` **content** (`-vv --tb=long`, diff the two logs), not just
whether the test name is in the FAILED list, or you'll misattribute a
partially-caused failure as fully pre-existing (or vice versa) and either
under-fix or over-fix it.

Related: [[cannot-touch-files-owned-by-parallel-agents]] — mid-investigation,
a new file can appear from another agent working concurrently in the same
repo; re-check `git status` timestamps before attributing a scan-test failure
to your own diff.
