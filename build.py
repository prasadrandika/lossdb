"""Join the hand-written notes with verified results into src/lossdb/bugs.json."""
import json, re
from pathlib import Path

HERE = Path(__file__).parent
SU = "https://github.com/simonw/sqlite-utils/"; TK = "https://github.com/python-poetry/tomlkit/"
SUC = "https://sqlite-utils.datasette.io/en/stable/changelog.html"
DE = "https://github.com/theskumar/python-dotenv/"; IC = "https://github.com/collective/icalendar/"
# id: (effect, when it happens, what to do, source)
UP = "Upgrade."
NOTES = {
 1: ("lost", "You call table.transform() on a table that has a generated column.", "Do not use transform() on tables with generated columns.", SU+"issues/1113"),
 2: ("lost", "You pass upsert_all() records that do not all have the same keys.", UP, SU+"issues/873"),
 3: ("changed", "You call upsert() with conversions= and the row already exists.", UP, SU+"issues/946"),
 4: ("changed", "You call table.transform() on a table with a COLLATE column.", UP, SU+"issues/954"),
 5: ("lost", "You call table.transform() on a table with CHECK constraints.", UP, SU+"issues/762"),
 6: ("lost", "You call table.transform() on a table whose foreign keys have ON DELETE or ON UPDATE actions.", UP, SUC),
 7: ("undone", "You call delete_where() and then close the connection without another commit.", UP, SU+"issues/815"),
 8: ("undone", "You write with db.execute() and close the connection without db.conn.commit().", "Upgrade, or call db.conn.commit() yourself.", SUC),
 9: ("changed", "You call table.lookup() with a value that is None.", UP, SUC),
 10: ("changed", "You call table.transform() on a table with a default such as (1+2) that does not end in a function call.", "Check the defaults after each transform().", SU+"pull/882"),
 11: ("moved", "You add a dict under a dotted key (a.b = 1) and other settings follow it.", "Add the new table at the top level, or compare the saved file with tomllib.", TK+"pull/588"),
 12: ("moved", "You replace a dotted value (a.b = 1) with a dict and other a.* keys follow it.", "Compare the saved file with tomllib before you write it.", TK+"issues/556"),
 13: ("lost", "You delete the last entry of an array of tables ([[a]]).", UP, TK+"pull/567"),
 14: ("lost", "You call update() on a table whose parts are spread over the file.", UP, TK+"blob/master/CHANGELOG.md"),
 15: ("lost", "You write a multiline string that starts with an empty line.", UP, TK+"blob/master/CHANGELOG.md"),
 16: ("moved", "You add a dict under a dotted key, then add a new top-level value.", UP, TK+"issues/543"),
 17: ("moved", "You replace a dotted table (a.b = 1) with a dict and other settings follow it.", UP, TK+"issues/513"),
 18: ("lost", "The .env file was saved with a UTF-8 byte order mark, as some Windows editors do.", UP, DE+"pull/640"),
 19: ("changed", "You save a value with backslashes, such as a Windows path, with set_key().", UP, DE+"pull/330"),
 20: ("changed", "You save a value that contains quotes with set_key().", UP, DE+"pull/330"),
 21: ("changed", "A category name contains a comma, such as 'Meeting, John'.", UP, IC+"issues/127"),
 22: ("lost", "A calendar file has a category with an unescaped colon, such as a URL.", UP, IC+"blob/main/CHANGES.rst"),
 23: ("changed", "A calendar field contains a link with %3A, %2C or similar escapes.", UP, IC+"blob/main/CHANGES.rst"),
 24: ("lost", "You write a list of lists that contains dicts.", "Use tomli-w or tomlkit to write TOML.", "https://github.com/uiri/toml/issues/281"),
 25: ("changed", "You write text that contains control characters such as \\x7f.", "Use tomli-w or tomlkit to write TOML.", "https://github.com/uiri/toml"),
 26: ("lost", "You export a dataset with 0, 0.0 or False in it to the Jira format.", "Turn the values into text before you export.", "https://github.com/jazzband/tablib/pull/643"),
 27: ("changed", "You export a dataset to the Jira format and a value contains a pipe (|).", "Replace | with \\| before you export.", "https://github.com/jazzband/tablib/issues/729"),
 28: ("changed", "You convert an HTML table and a cell contains a pipe (|).", "Pass escape_misc=True.", "https://github.com/matthewwithanm/python-markdownify/pull/319"),
}

def ranges(affected, order):
    groups = []
    for version in affected:
        if groups and order.index(version) == order.index(groups[-1][1]) + 1:
            groups[-1][1] = version
        else:
            groups.append([version, version])
    return ", ".join(a if a == b else f"{a} to {b}" for a, b in groups)


def main():
    results = json.loads((HERE / "results.json").read_text())
    bugs = []
    for number, (effect, when, advice, source) in NOTES.items():
        bug_id = f"LOSS-{number:04d}"
        code = (HERE / "repros" / f"{bug_id}.py").read_text()
        outcome = results[bug_id]["results"]
        order = list(outcome)
        affected = [v for v in order if outcome[v] == "LOST"]
        after = [v for v in order[order.index(affected[-1]) + 1:] if outcome[v] == "OK"]
        bugs.append({
            "id": bug_id, "package": results[bug_id]["package"],
            "title": re.match(r'"""(.*)', code).group(1), "effect": effect, "when": when, "advice": advice,
            "affected": affected, "fixed_in": after[0] if after else None,
            "newest_tested": order[-1], "source": source,
        })
    (HERE / "src/lossdb/bugs.json").write_text(json.dumps(bugs, indent=1, ensure_ascii=False) + "\n")
    page = [{**b, "ranges": ranges(b["affected"], list(results[b["id"]]["results"]))} for b in bugs]
    data = json.dumps(page, ensure_ascii=False).replace("<", "\\u003c")
    demos = json.dumps(json.loads((HERE / "demos.json").read_text()), ensure_ascii=False).replace("<", "\\u003c")
    template = (HERE / "docs/template.html").read_text()
    (HERE / "docs/index.html").write_text(template.replace("/*BUGS*/[]", data).replace("/*DEMOS*/[]", demos))
    print(len(bugs), "bugs,", sum(not b["fixed_in"] for b in bugs), "not fixed yet")

if __name__ == "__main__":
    main()
