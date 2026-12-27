# Tuning models & effort for this project

Each Consort role agent runs on a model (and reasoning effort) that the kit tunes per step. You can
override any of it for THIS project by editing `.lakebase/consort-config.json` under `roles.<role>`. The
override works the same whether the project runs on the `claude` or the `copilot` executor.

## Where

In `.lakebase/consort-config.json`:

```jsonc
{
  "roles": {
    "driver":      { "model": { "green": "sonnet", "refactor": "opus" } },
    "spec-author": { "model": "opus", "effort": { "breakdown": "high" } }
  }
}
```

- `model`: a string (applies to EVERY one of that role's turns) OR a per-step map `{ "<step>": "<model>" }`.
- `effort`: a level (all turns) OR a per-step map `{ "<step>": "<level>" }`.

A **scalar** flattens the kit's per-step tuning for that role (blunt). A **per-step map** changes only
the steps you name and leaves the rest on the tuned default (the scalpel). Omitting a role entirely
keeps the shipped tuning exactly as-is.

## Vocabulary

- Models (aliases): opus, sonnet, haiku. A fully-qualified id (e.g. `system.ai.claude-opus-5-5`, `anthropic/claude-...`) is also accepted and passed through untouched.
- Step keys: red, green, review, refactor, assess, repair, reflect, reconcile, reauthor, breakdown, propose, acs, estimate, architect, dba, test-list, ux.
- Effort levels: default, low, medium, high, xhigh, max (`default` omits the flag).

## Check it

After editing, validate your config against the kit's known set (catches typos + stale aliases and
suggests the closest replacement):

```bash
./scripts/lk consort-agent-model --doctor
```
