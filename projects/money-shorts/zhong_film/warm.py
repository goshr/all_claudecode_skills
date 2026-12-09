import shots
for sh in shots.SHOTS:
    for k in range(9):
        shots.render_frame(sh['t0'] + (sh['t1'] - sh['t0']) * k / 8.0 - (0.001 if k == 8 else 0))
print('warm ok', len(shots.SHOTS))
