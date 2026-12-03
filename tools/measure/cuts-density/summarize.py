#!/usr/bin/env python3
"""Turn shots.json + audio.json + density.json (from run_all.sh) into a Markdown summary.

Usage: python -I summarize.py OUTDIR > measured_auto.md
Only measured values; interpretation thresholds are stated inline so a reviewer can
disagree with them.
"""
import json, os, sys

def main():
    d = sys.argv[1]
    S = json.load(open(os.path.join(d, 'shots.json')))
    A = json.load(open(os.path.join(d, 'audio.json'))) if os.path.exists(os.path.join(d, 'audio.json')) else None
    D = json.load(open(os.path.join(d, 'density.json'))) if os.path.exists(os.path.join(d, 'density.json')) else None
    st = dict(S['stats']); p = print
    # cuts.txt is the source of truth: the detector writes it, a human may edit it after verify_cuts.py
    import statistics
    cuts = [float(x) for x in open(os.path.join(d, 'cuts.txt')).read().split()]
    det = [c['t'] for c in S['cuts']]
    removed = [c for c in det if all(abs(c - x) > 0.02 for x in cuts)]
    added = [c for c in cuts if all(abs(c - x) > 0.02 for x in det)]
    B = [0.0] + cuts + [st['duration']]
    S['shots'] = [dict(shot=k + 1, start=B[k], end=B[k + 1], dur=round(B[k + 1] - B[k], 3)) for k in range(len(B) - 1)]
    du = [x['dur'] for x in S['shots']]
    st.update(n_cuts=len(cuts), n_shots=len(du), asl=round(sum(du) / len(du), 3), median=round(statistics.median(du), 3),
              min=round(min(du), 3), max=round(max(du), 3))
    p('# Measured (auto)\n')
    p(f"- duration {st['duration']} s, {st['fps']} fps, {st['frames']} frames")
    p(f"- hard cuts {st['n_cuts']} → shots {st['n_shots']}; ASL {st['asl']} s, median {st['median']} s, min {st['min']} s, max {st['max']} s")
    p(f"- cut detector: diff/local-median > {S['params']['ratio']} and diff > {S['params']['min_diff']} (dissolves are not detected; check the contact sheet)")
    if removed or added:
        p(f"- cuts.txt hand-verified: removed detector false positives {removed}; added {added}")
    p('')
    p('| # | start | end | dur | edge % | luma | rgb |'); p('|---|---|---|---|---|---|---|')
    dens = {x['shot']: x for x in D['per_shot']} if D else {}
    for s in S['shots']:
        x = dens.get(s['shot'], {})
        p(f"| {s['shot']} | {s['start']:.3f} | {s['end']:.3f} | {s['dur']:.3f} | {x.get('edge', '')} | {x.get('luma', '')} | {x.get('rgb_hex', '')} |")
    if A:
        L, T = A['loudness'], A['tempo']
        p(f"\n## Audio\n- loudness {L['integrated_lufs']} LUFS integrated, true peak {L['true_peak_dbtp']} dBTP, LRA {L['lra_lu']} LU")
        p(f"- librosa beat_track {T['librosa_beat_track_bpm']} BPM (always returns a number; do not quote it alone)")
        p(f"- global pulse AC peak: percussive {T['pulse_ac_peak_perc']} @ {T['ac_bpm_perc']} BPM; <150 Hz {T['pulse_ac_peak_low']} @ {T['ac_bpm_low']} BPM; beat contrast {T['beat_contrast']}")
        p(f"- **beat verdict: {T['verdict']}** — coverage {T['beat_coverage']}, pulsed windows at {T['pulsed_windows'] or 'none'} s ({T['verdict_rule']})")
        p('- 5 s windows (start: perc AC@BPM / low AC@BPM): ' + ', '.join(
            f"{w['start']:.0f}s: {w['ac_peak_perc']}@{w['bpm_perc']} / {w['ac_peak_low']}@{w['bpm_low']}" for w in T['windows_5s']))
        G = A.get('grid')
        if G:
            p(f"- periodic grid in pulsed span: period {G['period_s']} s ({G['bpm']} BPM), grid onsets {G['first']}–{G['last']} s "
              f"({G['onsets_on_grid']} of {G['onsets_in_span']} onsets on grid). Cuts in that span on the grid: "
              f"{G['cuts_within_1frame_42ms']}/{G['n_cuts_in_span']} within ±42 ms (chance ≈{G['chance_within_42ms']}), "
              f"{G['cuts_within_84ms']}/{G['n_cuts_in_span']} within ±84 ms (chance ≈{G['chance_within_84ms']})")
        p(f"- silences (< {A['silences']['threshold_db']} dBFS, ≥0.25 s): {A['silences']['ranges'] or 'none'}")
        p('- RMS dBFS per second: ' + ' '.join(f'{i}:{v:.0f}' for i, v in enumerate(A['rms_db_per_s'])))
        p('- percussive onsets: ' + ' '.join(f'{x:.2f}' for x in A['onsets']['percussive']))
        p('- low (<150 Hz) onsets: ' + ' '.join(f'{x:.2f}' for x in A['onsets']['low_lt150Hz']))
        p('- high (>2 kHz) onsets: ' + ' '.join(f'{x:.2f}' for x in A['onsets']['high_gt2kHz']))
        p('- harmonic change points (s, strength): ' + ', '.join(f'{a}:{b}' for a, b in A['harmony']['change_points']))
        if A.get('cut_alignment_summary'):
            cs = A['cut_alignment_summary']
            p(f"\n### Cuts vs sound\n- {cs['cuts_with_onset_within_50ms']}/{cs['n_cuts']} cuts have an onset within ±50 ms, "
              f"{cs['cuts_with_onset_within_100ms']}/{cs['n_cuts']} within ±100 ms; {cs['cuts_with_level_jump_ge_6db']}/{cs['n_cuts']} cuts change level by ≥6 dB")
            ch = A.get('cut_alignment_chance')
            if ch:
                p(f"- chance baseline with {ch['n_onsets']} onsets: ~{ch['expected_within_50ms']} cuts within ±50 ms and ~{ch['expected_within_100ms']} within ±100 ms would happen at random — only alignment well above this is deliberate\n")
            p('| cut t | nearest onset | offset ms | nearest beat | offset ms | level jump dB |'); p('|---|---|---|---|---|---|')
            for c in A['cut_alignment']:
                p(f"| {c['t']:.3f} | {c['nearest_onset']} | {c['onset_offset_ms']} | {c['nearest_beat']} | {c['beat_offset_ms']} | {c['level_jump_db']} |")
        if A.get('event_alignment'):
            p('\n### Events vs sound\n| event | t | nearest onset | offset ms | level jump dB |'); p('|---|---|---|---|---|')
            for c in A['event_alignment']:
                p(f"| {c['label']} | {c['t']:.3f} | {c['nearest_onset']} | {c['onset_offset_ms']} | {c['level_jump_db']} |")
    if D:
        bars = ' ▁▂▃▄▅▆▇█'; sec = D['per_second']; mx = max(x['edge'] for x in sec) or 1; ml = max(x['luma'] for x in sec) or 1
        p('\n## Density / brightness per second\n```')
        p('edge  ' + ''.join(bars[min(8, int(x['edge'] / mx * 8.99))] for x in sec))
        p('luma  ' + ''.join(bars[min(8, int(x['luma'] / ml * 8.99))] for x in sec)); p('```')

if __name__ == '__main__':
    main()
