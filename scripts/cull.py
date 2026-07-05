#!/usr/bin/env python3
"""cull.py — directory-level light-frame quality culler (SubFrameSelector-equivalent).

Walks a folder of light subs, measures each frame's PSF quality (FWHM, eccentricity,
star count, background, noise) by reusing psf_image.measure(), ranks them by a composite
weight, and auto-flags statistical outliers for rejection. The default run is a dry-run
report (ranked table + CSV); `--apply` MOVES rejected frames to a Rejected/ folder — it
never deletes anything.

This is the batch driver the single-image tools lacked: it reuses frame_info.iter_files()
for enumeration + read_meta() for CFA/metadata, psf_image.measure() for the per-frame
metrics, and the spawn-Pool parallel pattern from moving_object.py.

    python3 scripts/cull.py <folder> [options]

Reject reasons (SubFrameSelector-style):
    fwhm         FWHM > median + N x MAD-sigma  (--max-fwhm-sigma, default 2.0)
    ecc          eccentricity > --max-ecc       (default 0.70, tuned for RedCat OSC)
    stars        usable star count < --min-stars (default 50)
    bg           background > median + N x MAD-sigma (--max-bg-sigma, off by default)
    unmeasurable no usable star fit (cloud / trailed / defocused)
    unreadable   header/pixel read failed (e.g. compressed XISF — see caveat)

Pure numpy/scipy via psf_image (no astropy). Reads FITS (.fit/.fits/.fts) and uncompressed
monolithic XISF; compressed XISF is flagged 'unreadable', not fatal to the batch.

Companion doc: 04_Processing/Pixinsight/Checks/Frame-Culling.md  ·  Tests: scripts/test_cull.py
"""
from __future__ import annotations
import argparse
import csv
import json
import multiprocessing as mp
import os
import shutil
import sys

import numpy as np

import psf_image as P
import frame_info as FI


# --------------------------------------------------------------------------- #
# Per-frame measurement (module-level worker → picklable for spawn Pool)       #
# --------------------------------------------------------------------------- #
def _measure_one(args):
    """Measure one frame. Returns a plain dict (status ok|unmeasurable|unreadable)."""
    path, cfa_pattern, function, max_stars, use_stars, k = args
    name = os.path.basename(path)
    try:
        meta = FI.read_meta(path)
    except Exception as e:
        return dict(status="unreadable", name=name, path=path, reason=f"meta ({e})")
    # single-channel OSC frame = raw Bayer mosaic → measure the green channel
    is_cfa = (meta["dims"][2] or 1) == 1
    cfa = "green" if is_cfa else None
    try:
        m = P.measure(path, function=function, max_stars=max_stars, use_stars=use_stars,
                      k=k, cfa=cfa, cfa_pattern=cfa_pattern, verbose=False)
    except RuntimeError as e:
        # measure() raises when no star passes the fit — cloud, trail, bad focus
        return dict(status="unmeasurable", name=name, path=path, reason=str(e))
    except Exception as e:
        return dict(status="unreadable", name=name, path=path, reason=str(e))
    return dict(status="ok", name=name, path=path,
                fwhm=m["fwhm"], fwhmx=m["fwhmx"], fwhmy=m["fwhmy"],
                fwhm_std=m["fwhm_std"], ecc=m["ecc"], beta=m["beta"],
                stars=m["n"], bg=m["bg"], sigma=m["sigma"],
                filter=meta.get("filter"), exposure=meta.get("exposure"),
                temp=meta.get("temp"))


def measure_folder(target, recursive=False, cfa_pattern="RGGB", function="moffat",
                   max_stars=200, use_stars=50, k=6.0, jobs=0, log=print):
    """Enumerate + measure every sub in `target`. Returns a list of per-frame dicts."""
    paths = list(FI.iter_files(target, recursive))
    if not paths:
        return []
    args = [(p, cfa_pattern, function, max_stars, use_stars, k) for p in paths]
    njobs = (os.cpu_count() or 1) if jobs <= 0 else jobs
    njobs = max(1, min(njobs, len(args)))
    if njobs > 1 and len(args) >= 4:
        log(f"measuring {len(args)} frames on {njobs} cores…")
        with mp.get_context("spawn").Pool(njobs) as pool:
            results = pool.map(_measure_one, args)
    else:
        log(f"measuring {len(args)} frames…")
        results = [_measure_one(a) for a in args]
    return results


# --------------------------------------------------------------------------- #
# Scoring + selection                                                         #
# --------------------------------------------------------------------------- #
def _mad_sigma(values):
    """Robust sigma via MAD (1.4826 x median abs deviation)."""
    v = np.asarray(values, float)
    med = float(np.median(v))
    mad = float(np.median(np.abs(v - med)) * 1.4826)
    return med, mad


def _norm(x, lo, hi, invert=False):
    """Scale x into [0,1] over [lo,hi]; flat range → 1.0. invert flips direction."""
    if hi <= lo:
        return 1.0
    t = (x - lo) / (hi - lo)
    t = min(1.0, max(0.0, t))
    return 1.0 - t if invert else t


def score_and_select(results, max_fwhm_sigma=2.0, max_ecc=0.60, min_stars=50,
                     max_bg_sigma=None):
    """Assign each frame a weight (0..100) and accept/reject verdict + reasons.

    Rejection is relative-to-the-night: FWHM/background thresholds are median + N x MAD
    over the frames that measured, so a good night isn't over-culled and a bad night is.
    Returns (frames, summary) where frames is sorted best→worst by weight.
    """
    ok = [r for r in results if r["status"] == "ok"]
    thresholds = {}
    if ok:
        fw = [r["fwhm"] for r in ok]
        bg = [r["bg"] for r in ok]
        fw_med, fw_mad = _mad_sigma(fw)
        bg_med, bg_mad = _mad_sigma(bg)
        fwhm_hi = fw_med + max_fwhm_sigma * fw_mad
        bg_hi = (bg_med + max_bg_sigma * bg_mad) if max_bg_sigma is not None else None
        thresholds = dict(fwhm_median=fw_med, fwhm_mad=fw_mad, fwhm_hi=fwhm_hi,
                          bg_median=bg_med, bg_mad=bg_mad, bg_hi=bg_hi,
                          max_ecc=max_ecc, min_stars=min_stars)
        # normalisation bounds for the composite weight
        fw_lo, fw_hi_n = min(fw), max(fw)
        st = [r["stars"] for r in ok]
        st_lo, st_hi = min(st), max(st)
        ec = [r["ecc"] for r in ok]
        ec_lo, ec_hi = min(ec), max(ec)
        for r in ok:
            f_score = _norm(r["fwhm"], fw_lo, fw_hi_n, invert=True)
            e_score = _norm(r["ecc"], ec_lo, ec_hi, invert=True)
            s_score = _norm(r["stars"], st_lo, st_hi)
            r["weight"] = round(100.0 * (0.5 * f_score + 0.3 * s_score + 0.2 * e_score), 1)
            reasons = []
            if r["fwhm"] > fwhm_hi:
                reasons.append("fwhm")
            if r["ecc"] > max_ecc:
                reasons.append("ecc")
            if r["stars"] < min_stars:
                reasons.append("stars")
            if bg_hi is not None and r["bg"] > bg_hi:
                reasons.append("bg")
            r["reasons"] = reasons
            r["verdict"] = "reject" if reasons else "accept"
    # unmeasurable / unreadable → always rejected, weight 0
    for r in results:
        if r["status"] != "ok":
            r["weight"] = 0.0
            r["reasons"] = [r["status"]]
            r["verdict"] = "reject"

    frames = sorted(results, key=lambda r: r["weight"], reverse=True)
    accepted = [r for r in frames if r["verdict"] == "accept"]
    rejected = [r for r in frames if r["verdict"] == "reject"]
    reason_counts = {}
    for r in rejected:
        for reason in r["reasons"]:
            reason_counts[reason] = reason_counts.get(reason, 0) + 1
    summary = dict(total=len(frames), measured=len(ok),
                   accepted=len(accepted), rejected=len(rejected),
                   reason_counts=reason_counts, thresholds=thresholds)
    return frames, summary


# --------------------------------------------------------------------------- #
# Output                                                                       #
# --------------------------------------------------------------------------- #
CSV_FIELDS = ["rank", "file", "verdict", "reasons", "weight", "fwhm", "fwhmx",
              "fwhmy", "ecc", "beta", "stars", "fwhm_std", "bg", "sigma",
              "filter", "exposure", "temp"]


def write_csv(path, frames):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_FIELDS)
        for i, r in enumerate(frames, 1):
            w.writerow([i, r["name"], r["verdict"], "|".join(r.get("reasons", [])),
                        r.get("weight", ""), _r(r.get("fwhm")), _r(r.get("fwhmx")),
                        _r(r.get("fwhmy")), _r(r.get("ecc"), 3), _r(r.get("beta"), 2),
                        r.get("stars", ""), _r(r.get("fwhm_std"), 3),
                        _r(r.get("bg"), 1), _r(r.get("sigma"), 3),
                        r.get("filter", ""), r.get("exposure", ""), r.get("temp", "")])


def _r(v, n=2):
    return round(v, n) if isinstance(v, (int, float)) else ""


def print_report(frames, summary, top=0):
    t = summary["thresholds"]
    print()
    if t:
        print(f"  FWHM median {t['fwhm_median']:.2f}px (MAD {t['fwhm_mad']:.2f}) "
              f"→ reject > {t['fwhm_hi']:.2f}px   ecc > {t['max_ecc']}   "
              f"stars < {t['min_stars']}")
    header = f"  {'rank':>4}  {'weight':>6}  {'fwhm':>5}  {'ecc':>4}  {'stars':>5}  {'bg':>7}  verdict"
    print(header)
    shown = frames if top <= 0 else frames[:top]
    for i, r in enumerate(frames, 1):
        if top > 0 and i > top and r["verdict"] == "accept":
            continue
        mark = "  " if r["verdict"] == "accept" else "✗ "
        fwhm = f"{r['fwhm']:.2f}" if r["status"] == "ok" else "  -"
        ecc = f"{r['ecc']:.2f}" if r["status"] == "ok" else "  -"
        stars = f"{r['stars']}" if r["status"] == "ok" else "-"
        bg = f"{r['bg']:.1f}" if r["status"] == "ok" else "-"
        why = ("" if r["verdict"] == "accept" else "  [" + ",".join(r["reasons"]) + "]")
        print(f"{mark}{i:>4}  {r.get('weight', 0):>6.1f}  {fwhm:>5}  {ecc:>4}  "
              f"{stars:>5}  {bg:>7}  {r['verdict']}{why}")
    print()
    rc = ", ".join(f"{k}:{v}" for k, v in summary["reason_counts"].items()) or "none"
    print(f"  {summary['accepted']} accept / {summary['rejected']} reject "
          f"of {summary['total']} ({summary['measured']} measured).  rejects → {rc}")


def apply_rejects(frames, reject_dir, log=print):
    """MOVE rejected frames into reject_dir (created if needed). Never deletes."""
    os.makedirs(reject_dir, exist_ok=True)
    moved = 0
    for r in frames:
        if r["verdict"] != "reject":
            continue
        src = r["path"]
        if not os.path.exists(src):
            continue
        dst = os.path.join(reject_dir, os.path.basename(src))
        shutil.move(src, dst)
        moved += 1
    log(f"moved {moved} rejected frame(s) → {reject_dir}")
    return moved


def _default_reject_dir(target, reject_dir):
    if os.path.isabs(reject_dir):
        return reject_dir
    # sibling of the lights folder: <OBJECT>/Lights → <OBJECT>/Rejected
    base = target.rstrip(os.sep)
    parent = os.path.dirname(base) if os.path.isdir(base) else os.path.dirname(base)
    return os.path.join(parent, reject_dir)


def _default_csv(target):
    base = target.rstrip(os.sep)
    parent = os.path.dirname(base) if os.path.isdir(base) else os.getcwd()
    return os.path.join(parent or os.getcwd(), "cull-measurements.csv")


# --------------------------------------------------------------------------- #
# Main                                                                         #
# --------------------------------------------------------------------------- #
def main(argv=None):
    ap = argparse.ArgumentParser(description="Directory light-frame quality culler.")
    ap.add_argument("folder", help="folder of light subs (or a single file)")
    ap.add_argument("--recursive", action="store_true", help="recurse into subfolders")
    ap.add_argument("--jobs", type=int, default=0,
                    help="parallel workers (0 = all cores, 1 = serial)")
    ap.add_argument("--max-fwhm-sigma", type=float, default=2.0,
                    help="reject FWHM > median + N x MAD-sigma (default 2.0)")
    ap.add_argument("--max-ecc", type=float, default=0.70,
                    help="reject eccentricity above this (default 0.70; "
                         "tuned for ASI2600MC+RedCat corner stars — lower to 0.60 to be aggressive)")
    ap.add_argument("--min-stars", type=int, default=50,
                    help="reject frames with fewer usable stars (default 50)")
    ap.add_argument("--max-bg-sigma", type=float, default=None,
                    help="also reject background > median + N x MAD-sigma (off by default)")
    ap.add_argument("--cfa-pattern", default="RGGB", help="Bayer pattern (default RGGB)")
    ap.add_argument("--function", choices=["moffat", "gaussian"], default="moffat")
    ap.add_argument("--csv", default=None, help="CSV output path (default: <parent>/cull-measurements.csv)")
    ap.add_argument("--top", type=int, default=0, help="print only the top N + all rejects")
    ap.add_argument("--json", action="store_true", help="emit machine-readable JSON to stdout")
    ap.add_argument("--apply", action="store_true", help="MOVE rejects to --reject-dir")
    ap.add_argument("--reject-dir", default="Rejected",
                    help="reject folder (default: Rejected/ beside the lights folder)")
    args = ap.parse_args(argv)

    log = (lambda *a, **k: None) if args.json else print
    results = measure_folder(args.folder, recursive=args.recursive,
                             cfa_pattern=args.cfa_pattern, function=args.function,
                             jobs=args.jobs, log=log)
    if not results:
        msg = f"no FITS/XISF frames found in {args.folder}"
        if args.json:
            print(json.dumps(dict(error=msg)))
        else:
            print(msg, file=sys.stderr)
        return 2

    frames, summary = score_and_select(
        results, max_fwhm_sigma=args.max_fwhm_sigma, max_ecc=args.max_ecc,
        min_stars=args.min_stars, max_bg_sigma=args.max_bg_sigma)

    csv_path = args.csv or _default_csv(args.folder)
    try:
        write_csv(csv_path, frames)
        summary["csv"] = csv_path
    except OSError as e:
        summary["csv"] = None
        log(f"  (could not write CSV: {e})")

    reject_dir = _default_reject_dir(args.folder, args.reject_dir)
    if args.apply:
        summary["moved"] = apply_rejects(frames, reject_dir, log=log)
        summary["reject_dir"] = reject_dir

    if args.json:
        out = dict(summary=summary,
                   frames=[{k: v for k, v in r.items() if k != "path"} for r in frames])
        print(json.dumps(out, default=lambda o: None))
    else:
        print_report(frames, summary, top=args.top)
        print(f"  measurements → {csv_path}")
        if not args.apply:
            print(f"  (dry-run — rerun with --apply to move {summary['rejected']} "
                  f"reject(s) to {reject_dir})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
