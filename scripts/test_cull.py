#!/usr/bin/env python3
"""Tests for cull.py — ranking, outlier rejection, apply-moves, JSON/CSV output.

Run from repo root:  python3 scripts/test_cull.py
No external deps beyond numpy/scipy (same as the script).
"""
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cull
import psf_image as P


def _inject_moffat(shape, stars, fwhm, beta=3.0, bg=100.0, noise=2.0, seed=0):
    """Synthetic image with Moffat stars of known FWHM (px). Mirrors test_psf_image."""
    rng = np.random.default_rng(seed)
    img = np.full(shape, bg, np.float64)
    s = fwhm / (2 * np.sqrt(2 ** (1 / beta) - 1))
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    for (x0, y0, amp) in stars:
        img += amp * (1 + (((xx - x0) ** 2 + (yy - y0) ** 2) / s ** 2)) ** (-beta)
    img += rng.normal(0, noise, shape)
    return img.astype(np.float32)


def _frame(path, fwhm, nstars=30, shape=(400, 400), seed=0, noise=2.0, amp=(3000, 9000)):
    rng = np.random.default_rng(seed)
    stars = [(rng.uniform(20, shape[1] - 20), rng.uniform(20, shape[0] - 20),
              rng.uniform(*amp)) for _ in range(nstars)]
    img = _inject_moffat(shape, stars, fwhm, noise=noise, seed=seed)
    P.write_fits(path, img)


def _make_folder(d, specs):
    """specs: list of (name, fwhm, nstars[, amp]). Writes FITS frames, returns folder path."""
    folder = os.path.join(d, "Lights")
    os.makedirs(folder)
    for i, spec in enumerate(specs):
        name, fwhm, nstars = spec[:3]
        amp = spec[3] if len(spec) > 3 else (3000, 9000)
        _frame(os.path.join(folder, name), fwhm, nstars=nstars, seed=i + 1, amp=amp)
    return folder


def test_ranking_sharp_beats_blurry():
    with tempfile.TemporaryDirectory() as d:
        folder = _make_folder(d, [
            ("sharp1.fits", 2.6, 40), ("sharp2.fits", 2.8, 40),
            ("mid.fits", 3.2, 40), ("soft.fits", 3.6, 40)])
        results = cull.measure_folder(folder, jobs=1, log=lambda *a, **k: None)
        frames, summary = cull.score_and_select(results, min_stars=15)
    by_name = {r["name"]: r for r in frames}
    assert by_name["sharp1.fits"]["status"] == "ok" and by_name["soft.fits"]["status"] == "ok"
    assert by_name["sharp1.fits"]["weight"] > by_name["soft.fits"]["weight"], \
        "sharp frame should outrank softer one"
    # ranked best->worst
    weights = [r["weight"] for r in frames]
    assert weights == sorted(weights, reverse=True), "frames not sorted by weight desc"
    print(f"  ranking: sharp {by_name['sharp1.fits']['weight']:.1f} > "
          f"soft {by_name['soft.fits']['weight']:.1f}")


def test_rejects_fwhm_outlier():
    with tempfile.TemporaryDirectory() as d:
        # bad frame is measurably blurry (dimmer so its star area stays under the
        # detection cap and it MEASURES a high FWHM, exercising the sigma-clip path)
        folder = _make_folder(d, [
            ("g1.fits", 2.8, 40), ("g2.fits", 2.9, 40), ("g3.fits", 3.0, 40),
            ("g4.fits", 3.1, 40), ("g5.fits", 2.7, 40),
            ("bad.fits", 4.3, 40, (2000, 4000))])
        results = cull.measure_folder(folder, jobs=1, log=lambda *a, **k: None)
        frames, summary = cull.score_and_select(results, max_fwhm_sigma=2.0, min_stars=15)
    bad = next(r for r in frames if r["name"] == "bad.fits")
    assert bad["status"] == "ok", f"bad frame should measure, got {bad['status']}"
    assert bad["verdict"] == "reject" and "fwhm" in bad["reasons"], \
        f"blurry frame not rejected for fwhm: {bad['verdict']} {bad.get('reasons')}"
    assert summary["accepted"] == 5, f"expected 5 accepts, got {summary['accepted']}"
    print(f"  fwhm outlier rejected (fwhm {bad['fwhm']:.2f}); {summary['accepted']} kept")


def test_rejects_low_star_count():
    with tempfile.TemporaryDirectory() as d:
        folder = _make_folder(d, [
            ("g1.fits", 2.8, 40), ("g2.fits", 2.9, 40), ("g3.fits", 3.0, 40),
            ("sparse.fits", 2.8, 6)])
        results = cull.measure_folder(folder, jobs=1, log=lambda *a, **k: None)
        frames, summary = cull.score_and_select(results, min_stars=20)
    sparse = next(r for r in frames if r["name"] == "sparse.fits")
    assert sparse["verdict"] == "reject" and "stars" in sparse["reasons"], \
        f"sparse frame not rejected for stars: {sparse.get('reasons')}"
    print(f"  low-star frame rejected ({sparse['stars']} stars < 20)")


def test_unmeasurable_is_flagged_not_fatal():
    with tempfile.TemporaryDirectory() as d:
        folder = os.path.join(d, "Lights")
        os.makedirs(folder)
        _frame(os.path.join(folder, "good.fits"), 2.8, nstars=40, seed=1)
        # pure noise, no stars → measure() raises → should be flagged unmeasurable
        rng = np.random.default_rng(9)
        P.write_fits(os.path.join(folder, "noise.fits"),
                     (100 + rng.normal(0, 2, (400, 400))).astype(np.float32))
        results = cull.measure_folder(folder, jobs=1, log=lambda *a, **k: None)
        frames, summary = cull.score_and_select(results, min_stars=15)
    noise = next(r for r in frames if r["name"] == "noise.fits")
    assert noise["status"] == "unmeasurable" and noise["verdict"] == "reject", \
        f"noise frame not flagged unmeasurable: {noise['status']}"
    assert summary["measured"] == 1, "good frame should still measure"
    print(f"  unmeasurable frame flagged, batch survived ({summary['measured']} measured)")


def test_apply_moves_rejects_without_deleting():
    with tempfile.TemporaryDirectory() as d:
        folder = _make_folder(d, [
            ("g1.fits", 2.8, 40), ("g2.fits", 2.9, 40), ("g3.fits", 3.0, 40),
            ("g4.fits", 2.7, 40), ("g5.fits", 3.1, 40), ("bad.fits", 6.5, 40)])
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cull.main([folder, "--apply", "--jobs", "1",
                            "--min-stars", "15", "--max-fwhm-sigma", "2.0"])
        assert rc == 0
        reject_dir = os.path.join(d, "Rejected")
        assert os.path.exists(os.path.join(reject_dir, "bad.fits")), "reject not moved"
        assert not os.path.exists(os.path.join(folder, "bad.fits")), "reject left in Lights"
        assert os.path.exists(os.path.join(folder, "g1.fits")), "accept was moved"
        # nothing deleted: 6 in == 5 accept + 1 reject out
        remaining = len([f for f in os.listdir(folder) if f.endswith(".fits")])
        moved = len([f for f in os.listdir(reject_dir) if f.endswith(".fits")])
        assert remaining + moved == 6, f"frame lost: {remaining}+{moved}"
    print(f"  --apply moved {moved} reject(s), kept {remaining}, deleted 0")


def test_json_output_schema():
    with tempfile.TemporaryDirectory() as d:
        folder = _make_folder(d, [("g1.fits", 2.8, 40), ("g2.fits", 3.0, 40)])
        buf = io.StringIO()
        with redirect_stdout(buf):
            cull.main([folder, "--json", "--jobs", "1", "--min-stars", "15"])
        out = json.loads(buf.getvalue())
    assert "summary" in out and "frames" in out
    assert out["summary"]["total"] == 2
    assert all("weight" in f and "verdict" in f for f in out["frames"])
    assert all("path" not in f for f in out["frames"]), "path should be stripped from JSON"
    print(f"  json schema OK ({out['summary']['total']} frames)")


def test_csv_written():
    with tempfile.TemporaryDirectory() as d:
        folder = _make_folder(d, [("g1.fits", 2.8, 40), ("g2.fits", 3.0, 40)])
        csv_path = os.path.join(d, "report.csv")
        buf = io.StringIO()
        with redirect_stdout(buf):
            cull.main([folder, "--jobs", "1", "--min-stars", "15", "--csv", csv_path])
        assert os.path.exists(csv_path)
        with open(csv_path) as fh:
            head = fh.readline().strip()
    assert head.startswith("rank,file,verdict"), f"unexpected CSV header: {head}"
    print("  csv written with expected header")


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
