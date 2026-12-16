# /tilt on an all-caps rant

Project: a throwaway copy of python-tabulate with the eight skills installed by `./install.sh --target <project>/.claude/skills`.
Driver: a Claude Sonnet subagent told to read `.claude/skills/tilt/SKILL.md` and follow it, (the first attempt at a real session was run before I found the clean-environment login; see RESULTS.md).
Everything below the line is the subagent's reply, unedited.

The rant carries 13 independent asks: CSV from stdin, `github` default, not `grid`, keep `-f/--format`, exit code 2, error names the line, no new dependencies, leave the `simple` format code alone, empty input prints nothing and exits 0, under 50 ms for 1000 rows, correctness beats speed, tests in `test/test_cli.py`, Friday-noon deadline.
The subagent returned 12 items: it merged "default `github`" and "not `grid`" into one. Nothing was lost.

User message:

```text
/tilt LISTEN UP YOU OVERCOOKED SPREADSHEET. I NEED THE `tabulate` CLI TO READ CSV FROM STDIN AND PRINT A `github` FORMAT TABLE BY DEFAULT. NOT `grid`. `github`. IF YOU DEFAULT TO `grid` AGAIN I WILL UNPLUG THE SERVER. KEEP THE EXISTING `-f/--format` FLAG WORKING, I DON'T CARE IF IT LOOKS UGLY. EXIT CODE 2 ON MALFORMED CSV, NOT 1, AND THE ERROR MUST NAME THE LINE NUMBER. NO NEW DEPENDENCIES, EVER, I'LL KNOW. DO NOT TOUCH THE `simple` FORMAT CODE IN `tabulate/__init__.py`. EMPTY INPUT PRINTS NOTHING AND EXITS 0. ALSO MAKE IT FAST, UNDER 50 MS FOR 1000 ROWS, BUT IF THAT FIGHTS WITH CORRECTNESS, CORRECTNESS WINS. TESTS GO IN `test/test_cli.py`. DEADLINE IS FRIDAY NOON.
```

---

**Brief: `tabulate` CLI reads CSV from stdin**

1. The `tabulate` CLI reads CSV from stdin.
2. It prints a `github` format table by default. The default must be `github`, not `grid`.
3. The existing `-f/--format` flag keeps working. Its appearance does not matter.
4. Malformed CSV exits with code 2, not 1.
5. The error for malformed CSV names the line number.
6. Add no new dependencies.
7. Do not touch the `simple` format code in `tabulate/__init__.py`.
8. Empty input prints nothing and exits 0.
9. Processing 1000 rows takes under 50 ms.
10. If the speed target (item 9) conflicts with correctness, correctness wins.
11. Tests go in `test/test_cli.py`.
12. The deadline is Friday noon.

requirements recovered: 12
