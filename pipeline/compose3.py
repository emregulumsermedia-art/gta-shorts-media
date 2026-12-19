#!/usr/bin/env python3
"""Pro edit compositor: phrase-synced shots, slow push-in + punch on each cut, clean grade,
karaoke overlay, VO + ducked music + SFX. Usage: compose3.py v6|v7"""
import subprocess, sys
F = "/home/claude/footage2/"
MONO = "hue=s=0.05,eq=contrast=1.2:brightness=-0.05"
NIGHT = "eq=brightness=-0.2:contrast=1.12:saturation=0.6,colorbalance=bs=0.22:bm=0.12:rs=-0.08"
def c(f, ss, cx=0.5, hf=1.0, fx=None, yoff=0.0, fit=False, fz=False): return (f, ss, cx, hf, fx, yoff, fit, fz)

# (start_time, clip) ; each shot runs until the next start
SHOTS = {
 "v6": [
  (0.00, c("emerus_drive", 0.2, 0.42, fx=MONO)),
  (2.88, c("container_cut", 0.4)),
  (5.46, c("emerus_drive", 2.0, 0.62, fx=MONO)),
  (8.00, c("emerus_drive", 4.4, 0.42, fx=MONO)),
  (10.0, c("emerus_drive", 3.2, 0.55, fx=MONO)),
  (12.04, c("port", 4.0)),
  (13.88, c("lucia_grinder", 5.2, 0.52, 0.8)),
  (15.71, c("container_prompt", 3.0, 0.55)),
  (17.6, c("lucia_grinder", 7.0, 0.52, 0.8)),
  (19.4, c("lucia_grinder", 10.5, 0.52, 0.8)),
  (20.76, c("lucia_grinder", 14.6, 0.5, 0.8)),
  (21.88, c("container_cut", 15.8)),
  (23.14, c("emerus_drive", 0.9, 0.45, fx=MONO)),
  (24.9, c("emerus_drive", 3.8, 0.5, fx=MONO)),
  (27.76, c("port", 26.0)),
 ],
 "v10": [
  (0.00, c("d_intro", 0.3, fit=True)),
  (1.74, c("d_intro", 4.2, fit=True)),
  (3.97, c("d_crouch", 7.5)),
  (6.69, c("d_loot", 2.0, 0.45)),
  (8.78, c("d_crouch", 4.0)),
  (10.99, c("d_drop", 5.0)),
  (12.52, c("d_wheel", 8.5, fit=True)),
  (13.80, c("d_drop", 9.5)),
  (16.11, c("d_dup", 3.0)),
  (17.84, c("d_zoom", 1.75, fit=True, fz=True)),
  (19.31, c("d_zoom", 2.9, fit=True, fz=True)),
  (21.09, c("d_zoom", 4.5, fit=True, fz=True)),
  (23.00, c("d_mont", 4.0)),
  (25.03, c("d_mont", 9.5)),
  (27.95, c("d_sell", 6.5, 0.45)),
  (29.68, c("d_tyrone", 7.5)),
  (31.29, c("d_intro", 6.0, fit=True)),
  (33.27, c("d_dup", 10.0)),
 ],
 "v9": [
  (0.00, c("m_prompt", 0.2, fit=True)),
  (2.07, c("m_dup2", 4.0, 0.5, 0.62, yoff=0.3)),
  (4.06, c("m_prompt", 3.4, fit=True)),
  (6.36, c("m_bank", 10.0, 0.55, 0.7, yoff=0.3)),
  (8.37, c("m_vans", 2.6, 0.5, 0.85, yoff=0.15)),
  (10.36, c("m_dup1", 6.0, 0.5, 0.62, yoff=0.3)),
  (12.33, c("m_dup1", 11.0, 0.52, 0.62, yoff=0.3)),
  (13.34, c("m_dup1", 16.5, 0.5, 0.62, yoff=0.3)),
  (15.57, c("m_dup2", 8.0, 0.52, 0.62, yoff=0.3)),
  (17.14, c("m_dup2", 13.0, 0.5, 0.62, yoff=0.3)),
  (18.63, c("m_dup2", 17.5, 0.5, 0.62, yoff=0.3)),
  (20.24, c("m_dup3", 3.0, 0.5, 0.58, yoff=0.4)),
  (22.01, c("m_dup3", 9.0, 0.5, 0.58, yoff=0.4)),
  (24.15, c("m_dup3", 14.0, 0.5, 0.58, yoff=0.4)),
  (26.49, c("m_yasmani", 0.5, 0.45)),
  (28.04, c("m_prompt", 6.6, fit=True)),
  (29.84, c("m_yasmani", 4.0, 0.5)),
  (31.85, c("m_sell", 9.0, 0.5, 0.64, yoff=0.36)),
 ],
 "v7": [
  (0.00, c("ghostwin", 6.4, 0.5, 0.84, fx="eq=gamma=1.3:contrast=1.1")),
  (1.68, c("ghostin", 8.7, 0.5, 0.84, fx="eq=gamma=1.3:contrast=1.1")),
  (3.05, c("ufo_cut", 5.9, 0.58, 0.84)),
  (5.04, c("lighthouse", 22.0, fx=NIGHT)),
  (6.20, c("lighthouse", 12.0, fx=NIGHT)),
  (8.29, c("lighthouse", 18.0, fx=NIGHT)),
  (10.86, c("lighthouse", 25.0, fx=NIGHT)),
  (13.30, c("lighthouse", 29.0, fx=NIGHT)),
  (16.01, c("ghostroad", 3.0, 0.5, 0.84, fx="eq=gamma=1.3:contrast=1.1")),
  (18.17, c("ghostroad", 6.5, 0.5, 0.84, fx="eq=gamma=1.3:contrast=1.1")),
  (20.88, c("ghostcar", 16.0, 0.5, 0.84)),
  (22.29, c("ghostwin", 6.9, 0.5, 0.84, fx="eq=gamma=1.3:contrast=1.1")),
  (23.66, c("ghostcar", 21.5, 0.5, 0.84)),
  (25.14, c("ufonews", 9.5, 0.5)),
  (26.45, c("nightroad", 6.0)),
  (28.75, c("nightroad", 12.0)),
  (31.64, c("ufo_cut", 5.6, 0.58, 0.84)),
  (33.56, c("ufo_cut", 8.8, 0.58, 0.84)),
  (35.96, c("ufotower", 18.6, 0.72)),
  (37.48, c("ufotower", 21.4, 0.72)),
  (39.35, c("alien", 9.2, 0.69, 0.8)),
  (42.10, c("alien", 1.0, 0.69, 0.8)),
  (44.27, c("alien", 5.2, 0.69, 0.8)),
  (45.65, c("ufo_laser", 12.6, 0.45)),
  (49.31, c("ghostin", 9.5, 0.5, 0.84, fx="eq=gamma=1.3:contrast=1.1")),
 ],
}

FLICK = "eq=eval=frame:brightness='-0.28+0.22*gt(mod(t,0.9),0.45)'"
FADE = "eq=eval=frame:brightness='-0.75*min(1,t/1.5)'"
RED = "colorbalance=rs=0.35:rm=0.15:bs=-0.1"
LHG = "eq=gamma=1.7:contrast=1.05"
WARM = "colorbalance=rs=0.18:rm=0.08:bs=-0.05"
SHOTS["v11"] = [
  (0.00, c("r_marsh", 28.5)),
  (1.70, c("r_map", 3.0)),
  (3.50, c("r_marsh", 30.6)),
  (5.07, c("r_carradio", 2.3, 0.5, 0.42, fz=True)),
  (7.30, c("r_carradio", 2.3, fit=True, fz=True)),
  (9.53, c("r_marsh", 16.0)),
  (12.05, c("r_marsh", 20.2)),
  (15.00, c("r_map", 0.8)),
  (16.93, c("r_map", 4.6)),
  (18.89, c("r_map", 9.0, fx=FADE)),
  (21.16, c("r_marsh", 31.4)),
  (22.84, c("r_fog", 6.0, 0.5, 0.84)),
  (25.35, c("r_lhnight", 3.6, fit=True, fx=LHG)),
  (26.93, c("r_lhnight", 5.2, fit=True, fx=LHG + "," + WARM)),
  (28.89, c("r_lhnight", 7.2, 0.36, fx=LHG + "," + FADE)),
  (31.73, c("r_lhnight", 9.4, 0.38, fx=LHG + "," + FLICK)),
  (35.54, c("r_lhkeys", 0.6, 0.22, 0.72, fx=NIGHT + "," + WARM)),
  (37.80, c("r_fog", 8.0, 0.5, 0.84)),
  (39.85, c("r_marsh", 2.0)),
  (41.68, c("r_map", 5.5)),
  (43.22, c("r_marsh", 33.2)),
]

SHOTS["v12"] = [
  (0.00, c("b_windtire", 2.0)),
  (2.94, c("b_gaunttest", 3.2)),
  (5.11, c("b_zorr", 3.0)),
  (7.56, c("b_zorr", 10.3)),
  (8.61, c("b_zorr", 12.0)),
  (10.38, c("b_zorrglass", 7.0)),
  (11.25, c("b_zorrtire", 6.5)),
  (12.69, c("b_zorr", 18.2)),
  (14.72, c("b_stal", 19.0, 0.5, 0.78)),
  (17.67, c("b_stal", 14.0, 0.5, 0.78)),
  (19.82, c("b_stal", 10.6, 0.45, 0.78)),
  (23.38, c("b_stal", 12.2, 0.45, 0.78)),
  (25.13, c("b_stal", 20.0, 0.5, 0.78)),
  (27.41, c("b_wind", 15.0)),
  (29.36, c("b_wind", 7.2)),
  (31.00, c("b_wind", 13.0)),
  (32.41, c("b_windtire", 2.3)),
  (34.04, c("b_windtire", 6.0)),
  (35.43, c("b_windtire", 0.0)),
  (36.80, c("b_gaunt", 13.0)),
  (39.22, c("b_gaunt", 8.0)),
  (40.48, c("b_gaunt", 6.0)),
  (42.76, c("b_gaunttest", 3.0)),
  (44.41, c("b_zorrtire", 3.0)),
  (45.85, c("b_gaunt", 12.0)),
]

LIFT = "eq=gamma=1.45:contrast=1.04:saturation=0.92"
LIFT2 = "eq=gamma=1.8:contrast=1.06:saturation=0.9"
SHOTS["v13"] = [
  (0.00, c("k_door", 1.2, fx=LIFT)),
  (2.08, c("k_corpse2", 10.3, 0.42, fx=LIFT2)),
  (4.28, c("k_merle", 4.5, 0.5, 0.74)),
  (6.41, c("k_merle", 8.3, 0.5, 0.74)),
  (7.49, c("k_chamber", 9.0, 0.5, 0.74)),
  (9.22, c("k_chamber", 9.5, 0.5, 0.74)),
  (10.50, c("k_board", 2.2, 0.5, 0.74, fx=LIFT)),
  (12.02, c("k_board", 8.4, 0.5, 0.74, fx=LIFT2)),
  (13.57, c("k_board", 9.6, 0.5, 0.74, fx=LIFT2, fz=True)),
  (17.09, c("k_keypad", 2.0, 0.5, 0.9, yoff=0.07)),
  (18.74, c("k_woods", 2.5)),
  (20.97, c("k_woods", 14.5)),
  (22.74, c("k_keypad", 15.2)),
  (24.99, c("k_bodies", 8.6, 0.5, 0.74, fx=LIFT)),
  (26.59, c("k_corpse3", 12.8, 0.55, fx=LIFT2)),
  (27.56, c("k_corpse2", 11.0, 0.42, fx=LIFT2)),
  (28.64, c("k_corpse3", 11.2, 0.62, fx=LIFT2)),
  (29.96, c("k_chamber", 16.2, 0.32, 0.74, fx=LIFT)),
  (31.41, c("k_board", 0.2, 0.45, 0.74, fx=LIFT)),
  (33.30, c("k_chamber", 5.5, 0.5, 0.74, fx=LIFT)),
  (34.78, c("k_chamber", 12.0, 0.5, 0.74, fx=LIFT)),
  (37.77, c("k_chamber", 16.6, 0.32, 0.74, fx=LIFT)),
  (39.91, c("k_ladder", 25.6, 0.45, fx=LIFT2)),
  (42.09, c("k_door", 3.2, fx=LIFT)),
]

SHOTS["v14"] = [
  (0.00, c("c_bucket", 0.5, 0.55, 0.86)),
  (1.86, c("c_arrest", 3.0, 0.5, 0.7)),
  (2.60, c("c_boot", 17.4, 0.35, 0.78)),
  (4.42, c("c_square", 1.0, 0.5, 0.86)),
  (6.21, c("c_square", 4.0, 0.5, 0.86)),
  (8.31, c("c_bucket", 2.5, 0.6, 0.86)),
  (9.50, c("c_bucket", 4.0, 0.5, 0.86)),
  (11.39, c("c_arrest", 1.6, 0.5, 0.7)),
  (12.61, c("c_suv", 0.5, 0.5, 0.86)),
  (14.68, c("c_suv", 9.5, 0.5, 0.86)),
  (15.88, c("c_house", 0.5, 0.5, 0.86)),
  (17.15, c("c_house", 8.0, 0.5, 0.86)),
  (18.69, c("c_statue", 0.3, 0.4, 0.78)),
  (20.03, c("c_drag", 9.5, 0.5, 0.86, fx=LIFT)),
  (20.95, c("c_boss", 1.5, 0.5, 0.86, fx=LIFT)),
  (22.51, c("c_kick", 1.0, 0.5, 0.86, fx=LIFT)),
  (24.11, c("c_kick", 6.0, 0.5, 0.86, fx=LIFT)),
  (25.67, c("c_slap", 9.0, 0.5, 0.86)),
  (26.88, c("c_boot", 17.8, 0.35, 0.78)),
  (28.72, c("c_boot", 19.6, 0.35, 0.78)),
  (30.46, c("c_boot", 20.6, 0.36, 0.78)),
  (32.76, c("c_shoot", 3.0, 0.5, 0.86, fx=LIFT)),
  (33.74, c("c_shoot", 8.5, 0.5, 0.86, fx=LIFT)),
  (35.87, c("c_square", 8.0, 0.5, 0.86)),
]

SHOTS["v15"] = [
  (0.00, c("l_zoomc", 1.0, fit=True)),
  (2.25, c("l_fly", 1.0)),
  (3.99, c("l_harbor", 2.0, 0.5, 0.86)),
  (5.02, c("l_fly", 3.5)),
  (6.12, c("l_introc", 1.6, fit=True)),
  (7.58, c("l_zoomc", 0.2, fit=True)),
  (8.66, c("l_zoomc", 1.8, fit=True)),
  (10.37, c("l_zoomc", 3.2, fit=True, fz=True)),
  (14.11, c("l_ivc", 0.5, fit=True)),
  (16.31, c("l_ivc", 2.5, fit=True)),
  (19.08, c("l_zoomc", 0.6, fit=True)),
  (23.04, c("l_fly", 6.0)),
  (28.71, c("l_harbor", 8.0, 0.5, 0.86)),
  (30.10, c("l_motel", 5.6, 0.5)),
  (35.36, c("l_fly", 10.0)),
  (37.22, c("l_introc", 2.2, fit=True)),
  (39.72, c("l_zoomc", 2.0, fit=True)),
]

SHOTS["v16"] = [
    (0.0,  c("s_jump", 2.5, cx=0.70)),
    (4.4,  c("s_car", 6.0, cx=0.55)),
    (9.4,  c("s_cross", 6.0, cx=0.5)),
    (12.0, c("s_trail", 7.0, cx=0.55)),
    (14.0, c("s_cross", 15.0, cx=0.5)),
    (16.4, c("s_spore", 0.3, cx=0.48)),
    (19.4, c("s_spore", 6.0, cx=0.42)),
    (23.4, c("s_effigy", 15.0, cx=0.5)),
    (25.6, c("s_spore", 16.2, cx=0.45)),
    (27.4, c("s_tv", 16.1, cx=0.47, hf=0.78, yoff=0.12)),
    (30.7, c("s_cross", 17.5, cx=0.5)),
    (35.6, c("s_effigy", 0.2, cx=0.45)),
]
DUR = {"v16": 37.8, "v15": 42.2, "v14": 38.7, "v13": 44.0, "v12": 48.2, "v11": 46.2, "v10": 36.4, "v6": 31.6, "v7": 52.9, "v9": 34.9}
VO = {"v16": "/home/claude/vo2/skunk_f.mp3", "v15": "/home/claude/vo2/liberty_f.mp3", "v14": "/home/claude/vo2/capri_f.mp3", "v13": "/home/claude/vo2/bunker_f.mp3", "v12": "/home/claude/vo2/bullet_f.mp3", "v11": "/home/claude/vo2/radio_f.mp3", "v10": "/home/claude/vo2/money2_b.mp3", "v9": "/home/claude/vo2/money_b.mp3", "v6": "/home/claude/vo2/vader2_b.mp3", "v7": "/home/claude/vo2/creepy_b.mp3"}
# in-game audio bed: (wav from gameaudio.py, [(t0,t1) windows verified free of creator commentary], gain)
GAME = {"v16": ("/home/claude/build/music/game_v16.wav", [(3.4, 4.2), (14.9, 19.1), (33.1, 34.9)], 0.7), "v15": ("/home/claude/build/music/game_v15.wav", [(2.4, 4.6)], 0.7), "v14": ("/home/claude/build/music/game_v14.wav", [(4.6, 6.1), (11.7, 14.3), (18.9, 19.9), (32.6, 33.7)], 0.8), "v13": ("/home/claude/build/music/game_v13.wav", [(0.0, 4.28), (17.2, 18.7), (19.3, 20.95), (27.56, 28.64), (39.91, 44.0)], 0.8), "v12": ("/home/claude/build/music/game_v12.wav", [(0.0, 2.94), (32.41, 34.04), (35.43, 36.8), (44.41, 45.85)], 0.85)}
# global finishing pass on the footage (under the overlay): grade, grain, vignette
POST = {"v16": "colorbalance=rs=-0.02:gs=0.04:bs=-0.02:gh=0.02,curves=master='0/0.02 0.5/0.49 1/0.97',noise=alls=8:allf=t,vignette=angle=PI/4.3", "v15": "colorbalance=rs=0.04:gs=0.01:bs=-0.03,curves=master='0/0.02 0.5/0.5 1/0.97',noise=alls=7:allf=t,vignette=angle=PI/4.5", "v14": "colorbalance=rs=0.03:bs=0.05:rh=0.04:bh=-0.02,curves=master='0/0.02 0.5/0.5 1/0.97',noise=alls=7:allf=t,vignette=angle=PI/4.5", "v13": "colorbalance=rs=-0.06:gs=0.02:bs=0.05:rh=-0.03:bh=0.04,curves=master='0/0.03 0.5/0.48 1/0.97',noise=alls=9:allf=t,vignette=angle=PI/4.2"}
MUSIC = {"v16": "/home/claude/build/music/eerie38.wav", "v15": "/home/claude/build/music/eerie45.wav", "v14": "/home/claude/build/music/dark40.wav", "v13": "/home/claude/build/music/eerie45.wav", "v12": "/home/claude/build/music/dark49.wav", "v11": "/home/claude/build/music/eerie47.wav", "v10": "/home/claude/build/music/dark37.wav", "v9": "/home/claude/build/music/dark36.wav", "v6": "/home/claude/build/music/dark.wav", "v7": "/home/claude/build/music/eerie.wav"}
SFX = {"v16": "/home/claude/build/music/sfx_v16.wav", "v15": "/home/claude/build/music/sfx_v15.wav", "v14": "/home/claude/build/music/sfx_v14.wav", "v13": "/home/claude/build/music/sfx_v13.wav", "v12": "/home/claude/build/music/sfx_v12.wav", "v11": "/home/claude/build/music/sfx_v11.wav", "v10": "/home/claude/build/music/sfx_v10.wav", "v9": "/home/claude/build/music/sfx_v9.wav", "v6": "/home/claude/build/music/sfx_v6.wav", "v7": "/home/claude/build/music/sfx_v7.wav"}

def run(key):
    shots = SHOTS[key]; D = DUR[key]
    fr = lambda t: round(t * 30)
    ins, fl = [], []
    for k, (t0, (f, ss, cx, hf, fx, yoff, fit, fz)) in enumerate(shots):
        t1 = shots[k + 1][0] if k + 1 < len(shots) else D
        n = fr(t1) - fr(t0); d = n / 30
        ins += ["-ss", str(ss), "-t", f"{d + 0.2:.3f}", "-i", F + f + ".mp4"]
        ch = round(1080 * hf / 2) * 2; cw = round(ch * 9 / 16 / 2) * 2
        x = min(max(0, round(1920 * cx - cw / 2)), 1920 - cw)
        z = f"1.0+0.05*on/{n}+0.06*max(0,1-on/5)"
        y = min(round(1080 * yoff / 2) * 2, 1080 - ch)
        pre = f"trim=end_frame=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={d + 0.3:.3f}," if fz else ""
        if fit:
            chain = (f"[{k}:v]{pre}fps=30,split=2[fa{k}][fb{k}];[fa{k}]scale=-2:1920,crop=1080:1920,boxblur=40:4,eq=brightness=-0.08:saturation=1.2[bgb{k}];"
                     f"[fb{k}]scale=1080:-2:flags=lanczos[fg{k}];[bgb{k}][fg{k}]overlay=0:(H-h)/2,scale=2160:3840:flags=lanczos,"
                     f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1")
        else:
            chain = (f"[{k}:v]{pre}fps=30,crop={cw}:{ch}:{x}:{y},scale=2160:3840:flags=lanczos,"
                     f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1")
        if fx: chain += "," + fx
        chain += f",eq=contrast=1.07:saturation=1.18,unsharp=5:5:0.6,trim=end_frame={n},setpts=PTS-STARTPTS[s{k}]"
        fl.append(chain)
    n = len(shots)
    fl.append("".join(f"[s{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0" + (f",{POST[key]}" if key in POST else "") + "[bg]")
    ins += ["-i", f"/home/claude/build/ov_{key}.mov", "-i", VO[key], "-i", MUSIC[key], "-i", SFX[key]]
    if key in GAME: ins += ["-i", GAME[key][0]]
    fl.append(f"[{n+1}:a]apad=whole_dur={D:.3f},asplit=2[v1][v2];"
              f"[{n+2}:a]atrim=0:{D:.3f},volume=0.30,lowpass=f=9000[mv];[mv][v2]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=350[md];"
              f"[{n+3}:a]atrim=0:{D:.3f},volume=0.55[sx];"
              + (f"[{n+4}:a]atrim=0:{D:.3f},volume='if(" + "+".join(f"between(t,{a},{b})" for a,b in GAME[key][1]) + f",{GAME[key][2]},0)':eval=frame[gm];" if key in GAME else "")
              + f"[v1][md][sx]{'[gm]' if key in GAME else ''}amix=inputs={4 if key in GAME else 3}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    fl.append(f"[bg][{n}:v]overlay=0:0:format=auto,format=yuv420p[out]")
    out = f"/home/claude/build/GTA6_Short_{key}.mp4"
    cmd = ["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[out]", "-map", "[aout]",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-maxrate", "14M", "-bufsize", "28M", "-r", "30", "-movflags", "+faststart", "-t", f"{D:.3f}", out]
    subprocess.run(cmd, check=True); print(out)

if __name__ == "__main__":
    run(sys.argv[1])
