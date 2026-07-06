#!/usr/bin/env python3
"""Tests for graxpert.py — QA verdict, sweep selection, JSON parse, binary discovery.

Exercises the pure decision logic (no GraXpert or PixInsight needed). If the GraXpert
binary IS present, a final smoke test confirms it is discoverable.

Run from repo root:  python3 scripts/test_graxpert.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graxpert as G


SAMPLE_JSON = {"primary": {
    "flatness": {"rel_spread": 0.0667},
    "oversub": {"neg_fraction": 0.0, "dark_tile_deficit_mad": 0.17},
    "wing": {"wing_mean_above_bg": 0.000523},
    "model": {"contrast": 0.036, "imprint_corr": -0.137},
}}


def test_parse_qa():
    m = G.parse_qa(SAMPLE_JSON)
    assert abs(m["rel_spread"] - 0.0667) < 1e-9
    assert abs(m["imprint_corr"] - (-0.137)) < 1e-9
    assert m["neg_fraction"] == 0.0 and abs(m["wing"] - 0.000523) < 1e-9
    print("  parse_qa: extracted rel_spread/imprint/wing OK")


def test_verdict_clean_passes():
    # the real NGC7000 0.9 result: imprint -0.137, no negatives → PASS
    passed, reasons = G.verdict(G.parse_qa(SAMPLE_JSON))
    assert passed and not reasons, reasons
    print("  verdict: clean 0.9 result passes")


def test_verdict_imprint_fail():
    m = dict(imprint_corr=0.55, neg_fraction=0.0)
    passed, reasons = G.verdict(m)
    assert not passed and any("imprint_corr" in r for r in reasons)
    print("  verdict: imprint_corr 0.55 fails (model traced object)")


def test_verdict_negatives_fail():
    m = dict(imprint_corr=0.1, neg_fraction=0.02)   # 2% negatives
    passed, reasons = G.verdict(m)
    assert not passed and any("negatives" in r for r in reasons)
    print("  verdict: 2% negatives fails (over-subtraction)")


def test_pick_best_prefers_wings_within_flatness():
    # three passing runs; the flattest also eats wings, a slightly-less-flat run keeps
    # more wing signal and is within 2x flatness → it should win
    results = [
        {"smoothing": 0.5, "qa": {"rel_spread": 0.040, "wing": 0.00040, "neg_fraction": 0, "imprint_corr": 0.1}},
        {"smoothing": 0.7, "qa": {"rel_spread": 0.050, "wing": 0.00055, "neg_fraction": 0, "imprint_corr": 0.05}},
        {"smoothing": 0.9, "qa": {"rel_spread": 0.067, "wing": 0.00052, "neg_fraction": 0, "imprint_corr": -0.14}},
    ]
    best = G.pick_best(results)
    assert best["smoothing"] == 0.7, best["smoothing"]   # most wing, within 2x of flattest (0.040)
    print("  pick_best: chose s=0.7 (most wing within 2x flatness)")


def test_pick_best_excludes_failing():
    # the only high-wing run FAILS on imprint → must not be chosen
    results = [
        {"smoothing": 0.5, "qa": {"rel_spread": 0.040, "wing": 0.00090, "neg_fraction": 0, "imprint_corr": 0.60}},
        {"smoothing": 0.9, "qa": {"rel_spread": 0.067, "wing": 0.00052, "neg_fraction": 0, "imprint_corr": -0.14}},
    ]
    best = G.pick_best(results)
    assert best["smoothing"] == 0.9, "must skip the imprint-failing high-wing run"
    print("  pick_best: excludes the QA-failing run")


def test_pick_best_none_pass():
    results = [{"smoothing": 0.5, "qa": {"rel_spread": 0.04, "wing": 0.0009, "neg_fraction": 0, "imprint_corr": 0.9}}]
    assert G.pick_best(results) is None
    print("  pick_best: returns None when nothing passes")


def test_find_graxpert_env_override():
    with tempfile.TemporaryDirectory() as d:
        fake = os.path.join(d, "GraXpert")
        open(fake, "w").close()
        assert G.find_graxpert(explicit=fake) == fake
        old = os.environ.get("GRAXPERT_BIN")
        os.environ["GRAXPERT_BIN"] = fake
        try:
            assert G.find_graxpert() == fake
        finally:
            if old is None:
                del os.environ["GRAXPERT_BIN"]
            else:
                os.environ["GRAXPERT_BIN"] = old
    print("  find_graxpert: honours explicit arg + $GRAXPERT_BIN")


def test_find_graxpert_missing_raises():
    old = os.environ.pop("GRAXPERT_BIN", None)
    try:
        # only raises if the macOS app / PATH binary is also absent
        if not os.path.exists(G.DEFAULT_MAC_BIN):
            try:
                G.find_graxpert(explicit="/nonexistent/graxpert")
                assert False, "should have raised"
            except FileNotFoundError:
                pass
            print("  find_graxpert: raises when no binary anywhere")
        else:
            print("  find_graxpert: (GraXpert installed — skip the missing-binary case)")
    finally:
        if old is not None:
            os.environ["GRAXPERT_BIN"] = old


def test_strip_img_ext_preserves_dotted_stem():
    # only a recognised extension is stripped; dots inside the stem stay
    assert G._strip_img_ext("a/b_EXPOSURE-300.00s_autocrop.xisf") == "a/b_EXPOSURE-300.00s_autocrop"
    assert G._strip_img_ext("a/b_EXPOSURE-300.00s_autocrop_GraXpert_s09") == \
        "a/b_EXPOSURE-300.00s_autocrop_GraXpert_s09"          # no real ext -> unchanged (the bug)
    assert G._strip_img_ext("x.FITS") == "x" and G._strip_img_ext("x.tif") == "x"
    print("  _strip_img_ext: strips known ext, keeps dotted stem/suffix OK")


def test_sweep_output_names_unique():
    # the regression: a dotted filename must yield a DISTINCT base per smoothing,
    # each retaining its _GraXpert_s.. suffix (was collapsing to ..._EXPOSURE-300)
    inp = "/tmp/masterLight_BIN-1_6248x4176_EXPOSURE-300.00s_FILTER-LPro_RGB_drizzle_2x_autocrop.xisf"
    bases = [G.output_base(inp, s) for s in (0.5, 0.7, 0.9)]
    assert len(set(bases)) == 3, f"sweep bases collided: {bases}"
    assert all(b.endswith(("_s05", "_s07", "_s09")) for b in bases), bases
    assert all("drizzle_2x_autocrop" in b for b in bases), "stem truncated: %s" % bases
    # explicit --output with a real extension is stripped once, cleanly
    assert G.output_base(inp, 0.9, output="/tmp/out.xisf") == "/tmp/out"
    print("  output_base: 3 distinct sweep names, stem intact OK")


def test_binary_discoverable_if_installed():
    try:
        b = G.find_graxpert()
        print(f"  smoke: GraXpert discovered at {b}")
    except FileNotFoundError:
        print("  smoke: GraXpert not installed — skipped")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    print(f"Running {len(tests)} tests...")
    failed = 0
    for t in tests:
        try:
            t()
            print(f"PASS {t.__name__}")
        except AssertionError as e:
            print(f"FAIL {t.__name__}: {e}")
            failed += 1
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)
