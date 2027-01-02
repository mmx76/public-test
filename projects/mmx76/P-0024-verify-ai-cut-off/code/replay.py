"""Replays a check on a line of patients in a given order, from every starting point.

x is 1 for a patient the AI got wrong (a miss among people with TB), in the order the patients came.
"""
import numpy as np

import checks


def replay(x, p0, p1, cap=300, win=checks.WIN):
    "for each start with cap patients left: +1 short, -1 close, 0 no call by the cap; and the number of patients used"
    up, down = checks.steps(p0, p1)
    path = np.concatenate([[0.], np.cumsum(np.where(np.asarray(x) == 1, up, down))])
    starts = len(x) - cap + 1
    call, used = np.zeros(starts, int), np.full(starts, cap)
    money = np.lib.stride_tricks.sliding_window_view(path, cap + 1)[:, 1:] - path[:starts, None]
    hi, lo = money >= np.log(win) - 1e-9, money <= -np.log(win) + 1e-9
    hit = hi | lo; any_ = hit.any(1); first = hit.argmax(1)
    call[any_] = np.where(hi[any_, first[any_]], 1, -1); used[any_] = first[any_] + 1
    return call, used


def cut_off(score, share):
    "flag exactly (as near as n allows) 1 - share of these people: the borrowed cut-off whose true rate is known"
    s = np.asarray(score, float)
    miss = np.zeros(len(s), int); miss[np.argsort(s, kind="stable")[:round(share * len(s))]] = 1
    return miss


def long_run_se(y, lag):
    "standard error of the average of a series whose neighbours overlap (Bartlett weights up to lag)"
    y = np.asarray(y, float) - np.mean(y); n = len(y)
    f = np.fft.rfft(y, 2 * n); acov = np.fft.irfft(f * np.conj(f))[:lag + 1] / n
    return np.sqrt(max(acov[0] + 2 * ((1 - np.arange(1, lag + 1) / (lag + 1)) * acov[1:]).sum(), 0) / n)


def replay_looks(x, bounds, sizes, cap=300):
    "the same for a check with scheduled looks (a fixed check is one look)"
    c = np.concatenate([[0], np.cumsum(x)]); starts = len(x) - cap + 1; s = np.arange(starts)
    call, used = np.zeros(starts, int), np.full(starts, sizes[-1])
    for (hi, lo), n in zip(bounds, sizes):
        k = c[s + n] - c[s]; open_ = call == 0
        call[open_ & (k >= hi)] = 1; call[open_ & (k <= lo)] = -1
        used[open_ & (call != 0)] = n
    return call, used


def day_order(date, rng):
    "people in order of date, at random within a day"
    return np.lexsort((rng.random(len(date)), np.asarray(date)))
