#!/usr/bin/env python3
"""Loudness, tempo / pulse presence, onsets, silences, harmony and cut alignment.

Usage:
  python -I audio_measure.py AUDIO OUTDIR [--cuts cuts.txt] [--events events.txt]
AUDIO can be any file ffmpeg reads (wav/m4a/webm/mp4).
--events: optional "time label" lines (e.g. visual events you want checked against sound).
Outputs: OUTDIR/audio.json, OUTDIR/audio_analysis.png; prints a summary.

How to read the pulse metrics (calibrated on the films measured so far):
  pulse_ac_peak  normalised autocorrelation peak of the percussive onset envelope in the
                 60-180 BPM lag range. Clear drum grooves typically > 0.3; beatless
                 ambient/sound-design beds < 0.15. A tempo is only meaningful if this is high.
  beat_contrast  mean onset strength ON tracked beats / mean onset strength overall. ~1.0
                 means librosa's beats landed on nothing special (no real beat); > 1.5 means
                 the beats coincide with real onsets.
  librosa's beat_track ALWAYS returns a tempo, even for music without a beat (on Linear
  Agent it returned 140 BPM, locked onto typing SFX). Never report that number without
  the two metrics above.
"""
import argparse, json, os, re, subprocess
import numpy as np
import librosa, librosa.display
import scipy.signal as ss
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def ebur128(path):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true',
                          '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = out[out.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', s).group(1).replace('-inf', '-120'))
    return dict(integrated_lufs=g('I'), lra_lu=g('LRA'), true_peak_dbtp=g('Peak'))

def read_times(p):
    if not p: return []
    out = []
    for line in open(p):
        line = line.strip()
        if not line or line.startswith('#'): continue
        parts = line.split(None, 1)
        out.append((float(parts[0]), parts[1] if len(parts) > 1 else ''))
    return out

def peaks(env, t, k=1.5):
    pk = librosa.util.peak_pick(env, pre_max=8, post_max=8, pre_avg=20, post_avg=20, delta=np.std(env) * k, wait=6)
    return [round(float(t[p]), 3) for p in pk]

def ac_tempo(env, sr, hop):
    e = env - env.mean()
    ac = librosa.autocorrelate(e, max_size=int(3 * sr / hop))
    ac = ac / (ac[0] + 1e-9)
    lags = np.arange(len(ac)) * hop / sr
    m = (lags >= 60 / 180) & (lags <= 60 / 60)
    i = np.argmax(ac[m])
    return float(ac[m][i]), float(60 / lags[m][i])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('audio'); ap.add_argument('outdir')
    ap.add_argument('--cuts'); ap.add_argument('--events')
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True)
    R = dict(file=os.path.basename(a.audio))
    R['loudness'] = ebur128(a.audio)
    sr, hop = 22050, 256
    # decode with ffmpeg so any container works (librosa/soundfile cannot read webm/opus or mp4)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.audio, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32).copy()
    R['duration'] = round(len(y) / sr, 3)
    t_of = lambda n: librosa.frames_to_time(np.arange(n), sr=sr, hop_length=hop)
    H, P = librosa.effects.hpss(y, margin=3.0)
    o_all = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    o_perc = librosa.onset.onset_strength(y=P, sr=sr, hop_length=hop)
    M = librosa.feature.melspectrogram(y=y, sr=sr, hop_length=hop, n_mels=128, fmax=sr / 2)
    mf = librosa.mel_frequencies(n_mels=128, fmax=sr / 2)
    o_low = librosa.onset.onset_strength(S=librosa.power_to_db(M[mf < 150]), sr=sr, hop_length=hop)
    o_hi = librosa.onset.onset_strength(S=librosa.power_to_db(M[mf > 2000]), sr=sr, hop_length=hop)
    t = t_of(len(o_all))
    # tempo / pulse
    tempo, beats = librosa.beat.beat_track(onset_envelope=o_perc, sr=sr, hop_length=hop)
    bt = librosa.frames_to_time(beats, sr=sr, hop_length=hop)
    pk_perc, bpm_perc = ac_tempo(o_perc, sr, hop)
    pk_low, bpm_low = ac_tempo(o_low, sr, hop)
    contrast = float(o_perc[beats].mean() / (o_perc.mean() + 1e-9)) if len(beats) else 0.0
    R['tempo'] = dict(librosa_beat_track_bpm=round(float(np.atleast_1d(tempo)[0]), 1),
                      pulse_ac_peak_perc=round(pk_perc, 3), ac_bpm_perc=round(bpm_perc, 1),
                      pulse_ac_peak_low=round(pk_low, 3), ac_bpm_low=round(bpm_low, 1),
                      beat_contrast=round(contrast, 2), n_beats=int(len(bt)),
                      beats=[round(float(b), 3) for b in bt])
    # windowed pulse (5 s): a real musical beat is SUSTAINED; typing / UI SFX make local pulses only
    win = []
    for s0 in np.arange(0, R['duration'] - 2.5, 5.0):
        m = (t >= s0) & (t < s0 + 5)
        if m.sum() > 40:
            p1, b1 = ac_tempo(o_perc[m], sr, hop); p2, b2 = ac_tempo(o_low[m], sr, hop)
            win.append(dict(start=float(s0), ac_peak_perc=round(p1, 3), bpm_perc=round(b1, 1),
                            ac_peak_low=round(p2, 3), bpm_low=round(b2, 1)))
    def same_tempo(b, ref):
        return any(abs(b * k - ref) / ref < 0.06 for k in (0.5, 1, 2))
    pulsed = [w for w in win if (w['ac_peak_perc'] >= 0.3 and same_tempo(w['bpm_perc'], bpm_perc)) or
              (w['ac_peak_low'] >= 0.3 and same_tempo(w['bpm_low'], bpm_low))]
    cov = len(pulsed) / max(1, len(win))
    verdict = ('sustained beat' if cov >= 0.5 else
               'local pulse only (often typing/UI SFX - check which windows)' if pulsed else 'no beat')
    R['tempo']['windows_5s'] = win
    R['tempo']['pulsed_windows'] = [w['start'] for w in pulsed]
    R['tempo']['beat_coverage'] = round(cov, 2)
    R['tempo']['verdict'] = verdict
    R['tempo']['verdict_rule'] = ('a 5 s window is pulsed if its AC peak >= 0.3 at the global tempo (+-6%, or x2 / x0.5) '
                                  'in the percussive or <150 Hz band; sustained beat if >= 50% of windows are pulsed')
    # onsets
    R['onsets'] = dict(percussive=peaks(o_perc, t), low_lt150Hz=peaks(o_low, t, 2.0), high_gt2kHz=peaks(o_hi, t))
    # rms & bands per second
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]; rt = t_of(len(rms))
    rms_db = 20 * np.log10(rms + 1e-9)
    R['rms_db_per_s'] = [round(float(20 * np.log10(np.mean(rms[(rt >= s) & (rt < s + 1)]) + 1e-9)), 1)
                         for s in range(int(np.ceil(R['duration'])))]
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)); f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    st = t_of(S.shape[1]); bands = [(20, 80), (80, 500), (500, 2000), (2000, 6000), (6000, 11000)]
    R['band_db_per_s'] = {f'{lo}-{hi}Hz': [round(float(20 * np.log10(S[(f >= lo) & (f < hi)][:, (st >= s) & (st < s + 1)].mean() + 1e-9)), 1)
                                          for s in range(int(np.ceil(R['duration'])))] for lo, hi in bands}
    # silences: runs >= 0.25 s below max(-60 dBFS, median level - 35 dB)
    thr = max(-60.0, float(np.median(rms_db)) - 35)
    quiet = rms_db < thr
    sil, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None: start = rt[i]
        if (not q or i == len(quiet) - 1) and start is not None:
            if rt[i] - start >= 0.25: sil.append([round(float(start), 3), round(float(rt[i]), 3)])
            start = None
    R['silences'] = dict(threshold_db=round(thr, 1), ranges=sil)
    # harmony
    C = librosa.feature.chroma_cqt(y=H, sr=sr, hop_length=512); ct = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=512)
    import scipy.ndimage as nd
    Cs = nd.uniform_filter1d(C, size=int(sr / 512), axis=1); lag = int(sr / 512)
    nov = np.r_[np.zeros(lag), np.linalg.norm(Cs[:, lag:] - Cs[:, :-lag], axis=0)]
    pk = librosa.util.peak_pick(nov, pre_max=20, post_max=20, pre_avg=40, post_avg=40, delta=0.05, wait=40)
    R['harmony'] = dict(chroma_mean={n: round(float(v), 2) for n, v in zip(NAMES, C.mean(1))},
                        change_points=[[round(float(ct[p] - 0.5), 2), round(float(nov[p]), 2)] for p in pk])
    cuts = [c for c, _ in read_times(a.cuts)]
    segs = [0.0] + cuts + [R['duration']] if cuts else list(np.arange(0, R['duration'], 5.0)) + [R['duration']]
    R['harmony']['segments'] = [dict(start=round(float(segs[i]), 3), end=round(float(segs[i + 1]), 3),
                                     top=[NAMES[j] for j in np.argsort(-C[:, (ct >= segs[i]) & (ct < segs[i + 1])].mean(1))[:4]])
                                for i in range(len(segs) - 1) if ((ct >= segs[i]) & (ct < segs[i + 1])).sum() > 2]
    # alignment of cuts / events to sound
    allon = sorted(set(R['onsets']['percussive'] + R['onsets']['low_lt150Hz'] + R['onsets']['high_gt2kHz']))
    def align(tt):
        near = min(allon, key=lambda x: abs(x - tt)) if allon else None
        nb = min(bt, key=lambda x: abs(x - tt)) if len(bt) else None
        i0 = np.searchsorted(rt, tt)
        before = float(np.mean(rms_db[max(0, i0 - 9):i0])) if i0 > 0 else float('nan')
        after = float(np.mean(rms_db[i0:i0 + 9]))
        return dict(t=round(tt, 3), nearest_onset=near, onset_offset_ms=None if near is None else round((near - tt) * 1000),
                    nearest_beat=None if nb is None else round(float(nb), 3),
                    beat_offset_ms=None if nb is None else round((nb - tt) * 1000),
                    level_jump_db=round(after - before, 1))
    R['cut_alignment'] = [align(c) for c in cuts]
    R['event_alignment'] = [dict(label=l, **align(tt)) for tt, l in read_times(a.events)]
    if cuts:
        offs = [abs(x['onset_offset_ms']) for x in R['cut_alignment'] if x['onset_offset_ms'] is not None]
        # chance baseline: share of the timeline lying within +-w of any onset, times the number of cuts
        grid = np.arange(0, R['duration'], 0.001); on = np.array(allon)
        def cover(w):
            if not len(on): return 0.0
            idx = np.searchsorted(on, grid); lo_ = on[np.clip(idx - 1, 0, len(on) - 1)]; hi_ = on[np.clip(idx, 0, len(on) - 1)]
            return float((np.minimum(np.abs(grid - lo_), np.abs(grid - hi_)) <= w).mean())
        R['cut_alignment_chance'] = dict(n_onsets=len(on), expected_within_50ms=round(cover(0.05) * len(cuts), 1),
                                         expected_within_100ms=round(cover(0.10) * len(cuts), 1))
        R['cut_alignment_summary'] = dict(n_cuts=len(cuts),
                                          cuts_with_onset_within_50ms=sum(o <= 50 for o in offs),
                                          cuts_with_onset_within_100ms=sum(o <= 100 for o in offs),
                                          cuts_with_level_jump_ge_6db=sum(abs(x['level_jump_db']) >= 6 for x in R['cut_alignment']))
    # periodic grid (beat or clock tick) inside the pulsed span, and cuts measured against it
    if R['tempo']['pulsed_windows']:
        span = (min(R['tempo']['pulsed_windows']), max(R['tempo']['pulsed_windows']) + 5.0)
        on = np.array([x for x in allon if span[0] <= x <= span[1]])
        base = 60.0 / bpm_perc
        best = None
        for per in np.arange(base * 0.98, base * 1.02, base * 0.0005):
            for ph in np.arange(0, per, 0.005):
                g = (on - ph) / per; hit = (np.abs(g - np.round(g)) * per < 0.04).sum()
                if best is None or hit > best[0]: best = (int(hit), float(per), float(ph))
        hit, per, ph = best
        grid_on = on[np.abs((on - ph) / per - np.round((on - ph) / per)) * per < 0.04]
        # extend span to where grid onsets actually occur
        g0, g1 = float(grid_on.min()), float(grid_on.max())
        in_cuts = [c for c in cuts if g0 - per / 2 <= c <= g1 + per / 2]
        offs = [round((c - (ph + np.round((c - ph) / per) * per)) * 1000) for c in in_cuts]
        R['grid'] = dict(period_s=round(per, 4), bpm=round(60 / per, 2), phase_s=round(ph, 3), first=round(g0, 2), last=round(g1, 2),
                         onsets_on_grid=hit, onsets_in_span=int(len(on)), grid_onsets=[round(float(x), 2) for x in grid_on],
                         cut_offsets_ms=dict(zip([round(c, 3) for c in in_cuts], offs)),
                         cuts_within_1frame_42ms=sum(abs(o) <= 42 for o in offs), cuts_within_84ms=sum(abs(o) <= 84 for o in offs),
                         n_cuts_in_span=len(in_cuts), chance_within_42ms=round(len(in_cuts) * 0.084 / per, 1),
                         chance_within_84ms=round(len(in_cuts) * 0.168 / per, 1))
    json.dump(R, open(os.path.join(a.outdir, 'audio.json'), 'w'), indent=1)
    # plot
    fig, ax = plt.subplots(4, 1, figsize=(18, 11), sharex=True)
    D = librosa.amplitude_to_db(S, ref=np.max)
    librosa.display.specshow(D, sr=sr, hop_length=hop, x_axis='time', y_axis='log', ax=ax[0]); ax[0].set_title('Spectrogram (log freq)')
    ax[1].plot(t, o_perc, lw=.7); ax[1].set_title('percussive onset strength (dots = tracked beats)')
    ax[1].plot(bt, np.interp(bt, t, o_perc), 'k.', ms=4)
    ax[2].plot(t[:len(o_low)], o_low, lw=.7, c='C1', label='<150Hz'); ax[2].plot(t[:len(o_hi)], o_hi, lw=.7, c='C2', label='>2kHz'); ax[2].legend(); ax[2].set_title('band onset')
    ax[3].plot(rt, rms_db, lw=.8); ax[3].set_title('RMS dBFS')
    for x in ax:
        for c in cuts: x.axvline(c, c='r', lw=1, alpha=.8)
    ax[3].set_xticks(np.arange(0, R['duration'] + 1, 1)); plt.tight_layout()
    plt.savefig(os.path.join(a.outdir, 'audio_analysis.png'), dpi=80)
    T = R['tempo']
    print(json.dumps(dict(loudness=R['loudness'], librosa_bpm=T['librosa_beat_track_bpm'],
                          pulse_ac_peak_perc=T['pulse_ac_peak_perc'], ac_bpm_perc=T['ac_bpm_perc'],
                          pulse_ac_peak_low=T['pulse_ac_peak_low'], beat_contrast=T['beat_contrast'],
                          beat_verdict=T['verdict'], beat_coverage=T['beat_coverage'], pulsed_windows=T['pulsed_windows'],
                          silences=R['silences']['ranges'], cut_alignment=R.get('cut_alignment_summary'))))

if __name__ == '__main__':
    main()
