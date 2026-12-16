# Runner failures seen on the Claude backend

Both came from `trip --backend claude` against a python-tabulate checkout, run from a sandbox that forces egress through an HTTP proxy.

## Proxy variables dropped

`backends.environment()` passed only an allowlist of variables, without `HTTP_PROXY` or `HTTPS_PROXY`. With them removed, `claude -p` reached no network and waited until the trip budget ran out.

```text
$ trip "what feature would make this table library weirdly delightful?" --backend claude --repo target --budget-seconds 120
Timed out during brief. Partial report in out-loop
real 2m0.398s
```

The same `claude -p` command exits in 1.4 s with the proxy variables kept and hangs for the full 25 s timeout with them removed.

## Brief rejected on an unexpected `assumptions` key

The brief prompt said "Flag assumptions separately" but the return shape had no field for them and the strict schema forbids extra keys. Claude added an `assumptions` array. The one retry did the same.

```text
trip: brief: $: Additional properties are not allowed ('assumptions' was unexpected)
```

Both raw replies, keys in order: `fact_sheet, assumptions, goal, constraints, success, boundaries, starting_doses`. Two of four runs failed this way before the prompt fix. A third failed on trailing text after the JSON (`Extra data`), and the fourth passed.

## Id list rejected at the final head

```text
$ trip "what feature would make this table library weirdly delightful?" --backend claude --repo target --budget-seconds 300
trip: expected every idea id exactly once
```

One run, no retry recorded, no partial report. The model's reply did not list each idea id exactly once. Not fixed.
