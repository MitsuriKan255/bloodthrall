#!/usr/bin/env python3
"""Takes the picture of a session of Bloodthrall Desktop, for the README and the website. The program, the compiler and
what the project prints are real; the replies of the model are scripted.

    python3 docs/images/desktop.py <program of the app>        macOS only. It needs a screen and `cwebp`
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT + "/desktop/tests")
import window
from run import Case, call

# The mistake is in `main`, out of the picture: what it shows is valid Blood.
CODE = """namespace tips

/// The tip in cents, rounded to the nearest cent.
pub fn tip(bill: u64, percent: u64) -> u64 {
    let cents = bill * percent
    (cents + 50) / 100
}

/// What each person pays. The shares always cover the bill.
pub fn share(total: u64, people: u64) -> u64 { (total + people - 1) / people }

fn money(cents: u64) -> str { "${cents / 100}.${cents / 10 % 10}${cents % 10}" }

pub fn main() needs { std.sys.Stdio } fails { std.sys.IoError } {
    let mut total = 4850 + tip(4850, 15)
    std.sys.Stdio.write_out("Bill    ${money(4850)}\\nTip      ${money(tip(4850, 15))}  (15 %)\\nTotal   ${money(total)}\\nEach    ${money(share(total, 3))}  (3 people)\\n")?
}
"""
TESTS = """namespace tips

test "rounds to the nearest cent" { assert tip(4850, 15) == 728 }
test "no tip" { assert tip(4850, 0) == 0 }
test "the shares cover the bill" { assert share(5578, 3) * 3 >= 5578 }
"""
SCRIPT = [
    {"text": "I will work in **whole cents**, so no amount is lost.", "calls": [call("new_project", name="tips")]},
    {"calls": [call("write_file", path="tips/main.blood", content=CODE)]},
    {"text": "The program is written."},
    {"text": "`let mut` is not Blood: locals are already mutable.", "calls": [
        call("edit_file", path="tips/main.blood", old="    let mut total", new="    let total"),
        call("write_file", path="tips/tips_tests.blood", content=TESTS)]},
    {"text": "`tips` splits a bill with its tip, in whole cents."},
]

c = Case(SCRIPT)
try:
    launcher, home = window.with_launcher(c)
    shot = c.dir + "/session.png"
    window.window(c, launcher, ["idle", "scale 2000", "size 1120 700", "wait 600", "type make a tip calculator with tests", "key enter", "wait 500", "idle", "wait 500",
                                "key cmd+r", "ran", "wait 600", "shot " + shot, "quit"], home=home, prefs={"met": True, "always": "files,run"})
    with open(shot, "rb") as f:
        size = f.read(24)[16:]
    size = int.from_bytes(size[:4], "big"), int.from_bytes(size[4:], "big")
    assert size == (2240, 1400), "the screen is too small for the picture: %s" % (size,)
    subprocess.run(["cwebp", "-quiet", "-q", "82", "-metadata", "none", "-resize", "2080", "1300", shot, "-o", ROOT + "/site/desktop-session.webp"], check=True)
    shutil.copy(shot, HERE + "/desktop.png")
finally:
    c.close()
