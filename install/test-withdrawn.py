"""Checks that a release titled DO NOT INSTALL is never picked or offered.  No AP and no network.

    python test-withdrawn.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("af", os.path.join(HERE, "arista-field.py"))
af = importlib.util.module_from_spec(spec)
sys.modules["af"] = af
spec.loader.exec_module(af)
FAILED = []


def check(name, ok, detail=""):
    print("%s  %s%s" % ("ok  " if ok else "FAIL", name, ("   (%s)" % (detail,)) if detail and not ok else ""))
    if not ok:
        FAILED.append(name)


def rel(n, title="", pre=True):
    return {"tag_name": "v1-%d-gabc" % n, "name": "v1-%d-gabc %s" % (n, title), "prerelease": pre,
            "published_at": "2026-12-%02dT00:00:00Z" % n, "assets": []}


def tags(pair):
    return tuple(r and r["tag_name"] for r in pair)


RELS = []
af.list_releases = lambda channel="stable": [r for r in RELS if channel == "testing" or not r["prerelease"]]
af.release_carries = lambda r, models: True

RELS[:] = [rel(9, "(testing): DO NOT INSTALL, it stops"), rel(8, "(testing)"), rel(7, "(stable)", False)]
check("testing: the newest build that was not taken back", tags(af.pick_release(["o435"], "testing")) == ("v1-8-gabc", None))
check("default: the stable one, and the newer build named is a good one", tags(af.pick_release(["o435"])) == ("v1-7-gabc", "v1-8-gabc"))
RELS[:] = [rel(9, "(testing): DO NOT INSTALL"), rel(8, "(testing): Do not install")]
check("only withdrawn builds: nothing is picked", all(af.pick_release(["o435"], c) == (None, None) for c in (None, "testing", "stable")))
check("only withdrawn builds: nothing is offered", af.choose_build("o435", None) is None)
RELS[:] = [rel(8, "(testing)"), rel(7, "(stable)", False)]
check("without a withdrawn build nothing changes", tags(af.pick_release(["o435"])) == ("v1-7-gabc", "v1-8-gabc"))
check("a release without a title is not withdrawn", not af.withdrawn({"name": None}))

print("%d failed" % len(FAILED) if FAILED else "all good")
sys.exit(1 if FAILED else 0)
