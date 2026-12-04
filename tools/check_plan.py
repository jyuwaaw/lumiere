"""Check a storyboard's plan JSON against a style's spec.json.

usage: python3 -I tools/check_plan.py styles/<style>/spec.json <plan.json>

The plan is what step 2 writes for each storyboard version:
{
  "duration": 51.0,
  "shots": [
    {"start": 0.0, "end": 3.8, "act": "setup", "method": "GEN",
     "product_ui": false, "wide": false, "ui": false, "logo": false, "brand_text": false,
     "entry": false, "still": false}
  ],
  "vo": {"words": 0, "start": null, "end": null},
  "sound_accents": [3.55, 40.6]
}
Acts are the style's own names (STYLE.md). Keys the plan cannot answer are listed as "manual".
"""
import json
import statistics
import sys


def rng(v):
    return (v[0], v[1]) if isinstance(v, list) else (v, v)


def main():
    if len(sys.argv) != 3 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    spec = json.load(open(sys.argv[1]))
    if len(spec) == 1 and isinstance(next(iter(spec.values())), dict):
        spec = next(iter(spec.values()))
    plan = json.load(open(sys.argv[2]))
    T = plan["duration"]
    # Counts scale with the film's length against the style's master; shot lengths do not.
    master = spec.get("master_s") or (spec.get("master") or {}).get("duration_s") or T
    k = T / master
    scale = lambda v: (round(rng(v)[0] * k), round(rng(v)[1] * k))
    shots = plan["shots"]
    for s in shots:
        s["len"] = round(s["end"] - s["start"], 3)
    lens = [s["len"] for s in shots]
    pct = lambda t: 100 * t / T
    act = lambda name: [s for s in shots if s.get("act") == name]
    first = lambda key: next((s for s in shots if s.get(key)), None)
    results = []

    def check(key, ok, got):
        results.append((key, "pass" if ok else "FAIL", got))

    for key, want in spec.items():
        if key in ("shots",) and not isinstance(want, dict):
            lo, hi = scale(want); check(f"{key} (scaled x{k:.2f})", lo <= len(shots) <= hi, len(shots))
        elif key == "mean_shot_s":
            lo, hi = rng(want); m = sum(lens) / len(lens); check(key, lo <= m <= hi, round(m, 2))
        elif key == "min_shot_s":
            check(key, min(lens) >= want, min(lens))
        elif key in ("ui_shot_s", "ui_mean_shot_s"):
            ui = [s["len"] for s in shots if s.get("ui")]
            if not ui:
                results.append((key, "manual", "no shot marked ui")); continue
            lo, hi = rng(want)
            if key == "ui_shot_s":
                check(key, all(lo <= v <= hi for v in ui), [min(ui), max(ui)])
            else:
                m = sum(ui) / len(ui); check(key, lo <= m <= hi, round(m, 2))
        elif key in ("product_ui_first_pct", "product_ui_first_pct_min"):
            s = first("product_ui")
            if not s:
                check(key, False, "no product_ui shot"); continue
            p = pct(s["start"])
            lo, hi = rng(want) if key == "product_ui_first_pct" else (want, 100)
            check(key, lo <= p <= hi, round(p, 1))
        elif key == "product_ui_max_s":
            v = sum(s["len"] for s in shots if s.get("product_ui")); check(key, v <= want, round(v, 2))
        elif key == "product_ui_appearances":
            n, prev = 0, False
            for s in shots:
                n += bool(s.get("product_ui")) and not prev; prev = bool(s.get("product_ui"))
            check(key, n == want, n)
        elif key == "longest_shot":
            s = max(shots, key=lambda x: x["len"]); check(key, s.get("act") == want, s.get("act"))
        elif key == "longest_shot_min_s":
            check(key, max(lens) >= want, max(lens))
        elif key == "wide_shot_count":
            n = sum(1 for s in shots if s.get("wide")); check(key, n == want, n)
        elif key == "wide_shot_pct":
            w = first("wide")
            if not w:
                check(key, False, "no wide shot"); continue
            lo, hi = rng(want); p = pct((w["start"] + w["end"]) / 2); check(key, lo <= p <= hi, round(p, 1))
        elif key == "vo_start_pct_min":
            st = plan.get("vo", {}).get("start")
            check(key, st is not None and pct(st) >= want, None if st is None else round(pct(st), 1))
        elif key == "vo_words":
            n = plan.get("vo", {}).get("words", 0); check(key, n == want, n)
        elif key == "vo_wpm":
            vo = plan.get("vo", {})
            if not vo.get("words"):
                check(key, False, "no vo"); continue
            w = 60 * vo["words"] / (vo["end"] - vo["start"]); lo, hi = rng(want); check(key, lo <= w <= hi, round(w))
        elif key == "feature_act_pct":
            v = pct(sum(s["len"] for s in act("features"))); lo, hi = rng(want); check(key, lo <= v <= hi, round(v, 1))
        elif key == "problem_loop_share_pct":
            v = pct(sum(s["len"] for s in act("problem_loop"))); lo, hi = rng(want); check(key, lo <= v <= hi, round(v, 1))
        elif key == "problem_loop_shot_s":
            v = [s["len"] for s in act("problem_loop")]; lo, hi = rng(want)
            check(key, bool(v) and all(lo <= x <= hi for x in v), [min(v), max(v)] if v else "no problem_loop")
        elif key in ("problem_loop_median_s", "collapse_median_s"):
            v = [s["len"] for s in act(key.split("_median")[0].replace("problem_loop", "problem_loop"))]
            lo, hi = rng(want)
            check(key, bool(v) and lo <= statistics.median(v) <= hi, round(statistics.median(v), 2) if v else "none")
        elif key == "collapse_shots":
            n = len(act("collapse")); lo, hi = scale(want); check(f"{key} (scaled x{k:.2f})", lo <= n <= hi, n)
        elif key == "still_shot_before_product_min_s":
            p = first("product_ui"); prev = [s for s in shots if p and s["end"] <= p["start"] and s.get("still")]
            check(key, bool(prev) and max(s["len"] for s in prev) >= want, max((s["len"] for s in prev), default=None))
        elif key == "post_product_mean_s":
            p = first("product_ui"); after = [s["len"] for s in shots if p and s["start"] > p["start"]]
            lo, hi = rng(want); m = sum(after) / len(after) if after else 0; check(key, lo <= m <= hi, round(m, 2))
        elif key == "logo_last_s_max":
            lg = first("logo"); check(key, bool(lg) and T - lg["start"] <= want, None if not lg else round(T - lg["start"], 2))
        elif key == "logo_last_pct_max":
            lg = first("logo"); check(key, bool(lg) and 100 - pct(lg["start"]) <= want, None if not lg else round(100 - pct(lg["start"]), 1))
        elif key == "brand_text_pct_min":
            b = first("brand_text"); check(key, bool(b) and pct(b["start"]) >= want, None if not b else round(pct(b["start"]), 1))
        elif key == "entry_first_s_max":
            e = first("entry"); check(key, bool(e) and e["start"] <= want, None if not e else e["start"])
        elif key == "sound_accents":
            n = len(plan.get("sound_accents", [])); lo, hi = rng(want); check(key, lo <= n <= hi, n)
        elif key == "long_shot_gt_3s_only_in_acts":
            bad = [s.get("act") for s in shots if s["len"] > 3 and s.get("act") not in want]; check(key, not bad, bad or "ok")
        elif key in ("subtitles", "title_cards"):
            n = sum(1 for s in shots if s.get(key[:-1])); check(key, n == want, n)
        elif key in ("style", "fps", "aspect", "master", "master_s", "size"):
            continue
        else:
            results.append((key, "manual", want))

    fails = [r for r in results if r[1] == "FAIL"]
    for k, st, got in results:
        print(f"{st:6}  {k:42} {got}")
    print(f"\n{len(fails)} fail, {sum(r[1] == 'pass' for r in results)} pass, {sum(r[1] == 'manual' for r in results)} manual")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
