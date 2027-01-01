#!/usr/bin/env python3
"""Tests of the front page's tiles and the menu in tools/build_site.py."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import build_site as B  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else ": " + detail))
    fails += 0 if ok else 1


def lightness(c):
    f = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]


def main():
    check("100 percent is said only when every size is verified", (B.percent(136, 137), B.percent(137, 137)) == ("99", "100"))
    check("a share under one percent is not shown as 0", (B.percent(1, 300), B.percent(0, 300), B.percent(3, 300)) == ("&lt;1", "0", "1"))
    check("no sizes at all does not divide by zero", B.percent(0, 0) == "0")
    shades = [B.shade(i / 200) for i in range(201)]
    check("every shade is a color", all(re.fullmatch(r"#[0-9a-f]{6}", s) for s in shades), str(shades[:3]))
    check("the scale starts and ends at its ends", (shades[0], shades[-1]) == (B.SCALE[0], B.SCALE[-1]), str((shades[0], shades[-1])))
    light = [lightness(s) for s in shades]
    check("more verified is never lighter", all(a >= b for a, b in zip(light, light[1:])))
    low = min((x + .05) / (lightness("#26282c") + .05) for x in light)
    check("the small text can be read on every shade (4.5 to 1 or more)", low >= 4.5, "%.2f" % low)
    menu = [p for _, p in B.NAV + B.ABOUT]
    check("no page is in the menu twice", len(set(menu)) == len(menu), str(menu))
    print("ALL PASS" if not fails else "%d FAILED" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
