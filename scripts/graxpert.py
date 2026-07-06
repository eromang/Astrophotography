#!/usr/bin/env python3
"""graxpert.py — headless GraXpert background extraction with an objective QA gate.

Runs GraXpert's command-line background-extraction on a linear master, saves the
corrected image **and the background model**, then measures the result with
gradient_check.py — reporting flatness, wing signal, and the decisive `imprint_corr`
(correlation of the extracted background with the object; > 0.30 means the model
traced the nebula and is subtracting real signal). Optionally sweeps several smoothing
values and picks the best objectively — the [[Gradient-MGC-vs-GraXpert-M42]] method,
automated.

    python3 scripts/graxpert.py <input.xisf> [--smoothing 0.9] [--sweep 0.5,0.7,0.9] ...

The QA verdict + sweep selection are pure functions (verdict/pick_best) so they are
unit-tested without needing GraXpert or PixInsight installed.

NOTE: GraXpert strips the astrometric solution from its output (WCS/Astrometric XISF
properties are dropped; only RA/Dec/scale hints survive). Re-run ImageSolver on the
result before SPCC/SPFC/MGC. For a drizzle-2x master, ImageSolver pixel size = 1.88 um.

Companion doc: 04_Processing/Pixinsight/Checks/GraXpert-Auto.md  ·  Tests: scripts/test_graxpert.py
"""
from __future__ import annotations
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MAC_BIN = "/Applications/GraXpert.app/Contents/MacOS/GraXpert"

# QA thresholds
IMPRINT_MAX = 0.30      # imprint_corr above this → background model traced the object
NEG_MAX = 0.005         # neg_fraction above this (0.5%) → over-subtraction


# --------------------------------------------------------------------------- #
# GraXpert discovery + invocation                                             #
# --------------------------------------------------------------------------- #
def find_graxpert(explicit=None):
    """Locate the GraXpert executable: explicit arg → $GRAXPERT_BIN → macOS app → PATH."""
    for cand in (explicit, os.environ.get("GRAXPERT_BIN"), DEFAULT_MAC_BIN,
                 shutil.which("graxpert"), shutil.which("GraXpert")):
        if cand and os.path.exists(cand):
            return cand
    raise FileNotFoundError(
        "GraXpert not found. Install /Applications/GraXpert.app or set GRAXPERT_BIN.")


_IMG_EXTS = (".xisf", ".fit", ".fits", ".fts", ".tif", ".tiff")


def _strip_img_ext(path):
    """Strip a trailing *recognised* image extension only.

    Plain os.path.splitext() chops at the last '.', which for filenames like
    '..._EXPOSURE-300.00s_..._GraXpert_s09' (no real extension) lands inside
    'EXPOSURE-300.00s' — truncating to '..._EXPOSURE-300' and dropping the
    per-smoothing '_GraXpert_s09' suffix, so every --sweep value overwrites the
    same file. Only remove an extension we actually recognise.
    """
    root, e = os.path.splitext(path)
    return root if e.lower() in _IMG_EXTS else path


def output_base(input_path, smoothing, output=None):
    """GraXpert output base path (no extension) for one run — pure, so it is unit-tested.

    Auto-generated names embed the smoothing (`_GraXpert_s09`) so --sweep values never
    overwrite each other, and dotted stems (`EXPOSURE-300.00s`) survive intact.
    """
    if output is None:
        stem = _strip_img_ext(input_path)
        output = f"{stem}_GraXpert_s{str(smoothing).replace('.', '')}"
    return _strip_img_ext(output)                # GraXpert appends the extension itself


def run_graxpert(input_path, smoothing, correction="Subtraction", output=None,
                 gpu=None, ai_version="1.0.1", binary=None, log=print):
    """Run background-extraction. Returns (corrected_path, background_path)."""
    binary = binary or find_graxpert()
    if not os.path.exists(input_path):
        raise FileNotFoundError(input_path)
    ext = os.path.splitext(input_path)[1] or ".xisf"
    base = output_base(input_path, smoothing, output)
    cmd = [binary, "-cli", "-cmd", "background-extraction",
           "-smoothing", str(smoothing), "-correction", correction,
           "-bg", "-ai_version", ai_version, "-output", base]
    if gpu is not None:
        cmd += ["-gpu", "true" if gpu else "false"]
    cmd.append(input_path)
    log(f"  graxpert: smoothing={smoothing} correction={correction} → {base}{ext}")
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"GraXpert failed (exit {proc.returncode}):\n{proc.stderr[-2000:]}")
    corrected = f"{base}{ext}"
    background = f"{base}_background{ext}"
    if not os.path.exists(corrected):                # fall back to a glob if naming differs
        hits = [f for f in os.listdir(os.path.dirname(corrected) or ".")
                if f.startswith(os.path.basename(base)) and "_background" not in f]
        if hits:
            corrected = os.path.join(os.path.dirname(corrected), hits[0])
    if not os.path.exists(background):
        background = None
    return corrected, background


# --------------------------------------------------------------------------- #
# QA via gradient_check.py                                                     #
# --------------------------------------------------------------------------- #
def run_gradient_check(corrected, background=None):
    """Call gradient_check.py --json and return its parsed dict."""
    cmd = [sys.executable, os.path.join(HERE, "gradient_check.py"), corrected, "--json"]
    if background:
        cmd += ["--model", background]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"gradient_check failed:\n{proc.stderr[-1000:]}")
    return json.loads(proc.stdout)


def parse_qa(gc_json):
    """Flatten the gradient_check JSON into the scalars the verdict needs."""
    p = gc_json.get("primary", gc_json)
    return dict(
        rel_spread=p["flatness"]["rel_spread"],
        neg_fraction=p["oversub"]["neg_fraction"],
        dark_tile_deficit=p["oversub"]["dark_tile_deficit_mad"],
        wing=p["wing"]["wing_mean_above_bg"],
        imprint_corr=p.get("model", {}).get("imprint_corr"),
        contrast=p.get("model", {}).get("contrast"),
    )


def verdict(m, imprint_max=IMPRINT_MAX, neg_max=NEG_MAX):
    """PASS/FAIL a single GraXpert result. Returns (passed, reasons)."""
    reasons = []
    ic = m.get("imprint_corr")
    if ic is not None and ic > imprint_max:
        reasons.append(f"imprint_corr {ic:.3f} > {imprint_max} (model traced the object)")
    if m.get("neg_fraction", 0.0) > neg_max:
        reasons.append(f"negatives {m['neg_fraction']*100:.2f}% > {neg_max*100:.1f}% (over-subtraction)")
    return (not reasons), reasons


def pick_best(results, imprint_max=IMPRINT_MAX, neg_max=NEG_MAX):
    """Choose the best sweep result. Among runs that PASS the QA gate, prefer the one
    with the MOST wing signal whose flatness is within 2x of the flattest passing run
    (mirrors gradient_check's --against rule: don't 'win' flatness by eating the nebula).
    Returns the chosen result dict, or None if none pass."""
    passing = [r for r in results if verdict(r["qa"], imprint_max, neg_max)[0]]
    if not passing:
        return None
    flattest = min(r["qa"]["rel_spread"] for r in passing)
    eligible = [r for r in passing if r["qa"]["rel_spread"] <= 2.0 * flattest]
    return max(eligible, key=lambda r: r["qa"]["wing"])


# --------------------------------------------------------------------------- #
# Main                                                                         #
# --------------------------------------------------------------------------- #
def _run_one(input_path, smoothing, args, log):
    corrected, bg = run_graxpert(input_path, smoothing, correction=args.correction,
                                 output=(args.output if not args.sweep else None),
                                 gpu=args.gpu, binary=args.binary, log=log)
    qa = parse_qa(run_gradient_check(corrected, bg))
    passed, reasons = verdict(qa, args.imprint_max, NEG_MAX)
    return dict(smoothing=smoothing, corrected=corrected, background=bg,
                qa=qa, passed=passed, reasons=reasons)


def _fmt(r):
    q = r["qa"]
    ic = f"{q['imprint_corr']:+.3f}" if q["imprint_corr"] is not None else "  -  "
    flag = "PASS" if r["passed"] else "FAIL"
    return (f"  s={r['smoothing']:<4} rel_spread {q['rel_spread']:.4f}  "
            f"wing {q['wing']:.6f}  neg {q['neg_fraction']*100:.2f}%  "
            f"imprint {ic}  [{flag}]"
            + ("" if r["passed"] else "  " + "; ".join(r["reasons"])))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Headless GraXpert background extraction + QA gate.")
    ap.add_argument("input", help="linear master (.xisf/.fits)")
    ap.add_argument("--smoothing", type=float, default=0.9, help="GraXpert smoothing 0..1 (default 0.9)")
    ap.add_argument("--sweep", default=None, help="comma list of smoothing values to compare, e.g. 0.5,0.7,0.9")
    ap.add_argument("--correction", choices=["Subtraction", "Division"], default="Subtraction")
    ap.add_argument("--output", default=None, help="output path (single-run only)")
    ap.add_argument("--gpu", choices=["true", "false"], default=None)
    ap.add_argument("--imprint-max", type=float, default=IMPRINT_MAX,
                    help="fail if imprint_corr exceeds this (default 0.30)")
    ap.add_argument("--binary", default=None, help="path to GraXpert executable")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    args.gpu = None if args.gpu is None else (args.gpu == "true")
    log = (lambda *a, **k: None) if args.json else print

    try:
        smoothings = ([float(s) for s in args.sweep.split(",")] if args.sweep
                      else [args.smoothing])
        results = [_run_one(args.input, s, args, log) for s in smoothings]
    except (FileNotFoundError, RuntimeError) as e:
        if args.json:
            print(json.dumps({"error": str(e)}))
        else:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    best = pick_best(results, args.imprint_max) if args.sweep else (
        results[0] if results[0]["passed"] else None)

    if args.json:
        print(json.dumps({"results": results, "best_smoothing": best["smoothing"] if best else None}))
    else:
        print()
        for r in results:
            mark = "→ " if (best and r is best) else "  "
            print(mark + _fmt(r))
        print()
        if best:
            print(f"  WINNER: smoothing {best['smoothing']}  →  {best['corrected']}")
        else:
            print("  ⚠️  no run passed the QA gate — raise --smoothing (gentler) or skip gradient removal.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
