# Real Claude Code session: /tilt

Driver: a real `claude -p --model sonnet --setting-sources project` session started in the throwaway project, where `install.sh --target` had put the skills in `.claude/skills`, with a clean environment (proxy variables only).

The rant carries 13 independent asks (see ../tilt.md). The session returned 11 items: it merged "default `github`" with "not `grid`" and "under 50 ms" with "correctness wins". Nothing was lost, but the skill asks for one item per requirement, and it added a closing paragraph the skill did not ask for.

Skills the session listed from the project install: bad-trip, ego-death, integrate, microdose, set-and-setting, sitter, tilt, trip.

User message:

```text
/tilt LISTEN UP YOU OVERCOOKED SPREADSHEET. I NEED THE `tabulate` CLI TO READ CSV FROM STDIN AND PRINT A `github` FORMAT TABLE BY DEFAULT. NOT `grid`. `github`. IF YOU DEFAULT TO `grid` AGAIN I WILL UNPLUG THE SERVER. KEEP THE EXISTING `-f/--format` FLAG WORKING, I DON'T CARE IF IT LOOKS UGLY. EXIT CODE 2 ON MALFORMED CSV, NOT 1, AND THE ERROR MUST NAME THE LINE NUMBER. NO NEW DEPENDENCIES, EVER, I'LL KNOW. DO NOT TOUCH THE `simple` FORMAT CODE IN `tabulate/__init__.py`. EMPTY INPUT PRINTS NOTHING AND EXITS 0. ALSO MAKE IT FAST, UNDER 50 MS FOR 1000 ROWS, BUT IF THAT FIGHTS WITH CORRECTNESS, CORRECTNESS WINS. TESTS GO IN `test/test_cli.py`. DEADLINE IS FRIDAY NOON.
```

## Tool calls

None.

Turns: 1. Error: False.

## Reply

---

# Brief: `tabulate` CLI

1. The `tabulate` CLI reads CSV from stdin.
2. With no format given, the CLI prints a table in the `github` format. The default must not be `grid`.
3. The existing `-f/--format` flag keeps working. The appearance of output produced through that flag is not a concern.
4. Malformed CSV makes the CLI exit with code 2, not 1.
5. The error message for malformed CSV names the line number.
6. No new dependencies are added.
7. The `simple` format code in `tabulate/__init__.py` is not modified.
8. Empty input prints nothing and exits 0.
9. The CLI handles 1000 rows in under 50 ms. If this conflicts with correctness, correctness wins.
10. Tests go in `test/test_cli.py`.
11. The deadline is Friday noon.

No conflicts found. The one possible tension is items 3 and 9. Item 9 states its own priority rule, so I didn't treat it as a conflict.

requirements recovered: 11
