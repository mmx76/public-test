import csv
import pathlib
import warnings

import numpy as np
import pytest
from scipy import stats

import chartlocal as cl
from chartlocal._adjust import _refit
from chartlocal._families import loglik, quantile, shift, zscore

HERE = pathlib.Path(__file__).parent / "synthetic"
CHART = {"mu": 2.5, "sigma": 0.08, "nu": 1.2}
SD = (0.05, 0.1)


def rows(name):
    with open(HERE / name, newline="") as f:
        return list(csv.DictReader(f))


def column(table, name):
    return np.array([float(r[name] or "nan") for r in table])


def site(seed, n, a=0.0, b=0.0, par=CHART, family="GG"):
    z = np.random.default_rng(seed).normal(size=n)
    return quantile(z, shift(tuple(np.full(n, v) for v in par.values()), a, b), family)


@pytest.mark.filterwarnings("ignore")
def test_shared_cases():
    """The same made-up people and expected numbers as the R tests."""
    people = rows("people.csv")
    for c in rows("cases.csv"):
        p = [r for r in people if r["case"] == c["case"]]
        n, names = int(c["n"]), ["mu", "sigma", "nu"] + (["tau"] if c["family"] == "BCT" else [])
        par, y = {k: column(p, k) for k in names}, column(p, "y")
        sd = (float(c["sd_mu"]), float(c["sd_sigma"])) if c["method"] == "eb" else None
        a = cl.adjust_chart(y[:n], {k: v[:n] for k, v in par.items()}, c["family"], sd, c["method"], float(c["level"]), mu_link=c["mu_link"])
        for name in ("mu_shift", "sigma_shift", "cutoff") + (("loglik",) if c["loglik"] else ()):
            assert getattr(a, name) == pytest.approx(float(c[name]), abs=1e-8, rel=1e-8), (c["case"], name)
        s, i, at = cl.chart_score(a, y, par), cl.chart_interval(a, par), cl.site_params(a, par)
        for got, name in ((s["centile"], "centile"), (s["z"], "z"), (i["lower"], "lower"), (i["upper"], "upper"),
                          (at["mu"], "site_mu"), (at["sigma"], "site_sigma")):
            np.testing.assert_allclose(got, column(p, name), rtol=1e-7, atol=1e-8, err_msg=c["case"] + name)
        assert (s["flagged"] == column(p, "flagged").astype(bool)).all()


@pytest.mark.parametrize("family,shape", [("GG", (1.5,)), ("GG", (-0.7,)), ("BCT", (0.8, 9.0)), ("BCT", (-1.5, 5.0)), ("BCCG", (1.1, np.inf))])
@pytest.mark.parametrize("unit", [None, 2.5])
def test_derivatives(family, shape, unit):
    par = tuple(np.full(15, v) for v in (2.5, 0.12) + shape)
    y, h = quantile(np.random.default_rng(1).normal(size=15), par, family), 1e-5
    f = lambda a, b: loglik(y, par, family, a, b, unit)
    _, g, H = f(0.04, 0.1)
    up, down, more, less = f(0.04 + h, 0.1), f(0.04 - h, 0.1), f(0.04, 0.1 + h), f(0.04, 0.1 - h)
    np.testing.assert_allclose(g, [(up[0] - down[0]) / (2 * h), (more[0] - less[0]) / (2 * h)], rtol=1e-6)
    np.testing.assert_allclose(H, [(up[1][0] - down[1][0]) / (2 * h), (more[1][0] - less[1][0]) / (2 * h), (more[1][1] - less[1][1]) / (2 * h)], rtol=1e-6)


def test_gg_matches_scipy():
    """GG(mu, sigma, nu) is a gamma distribution for (y / mu)^nu."""
    y, (mu, sigma, nu) = np.linspace(1.8, 3.3, 9), CHART.values()
    th = 1 / (sigma * nu) ** 2
    ref = stats.gengamma(th, nu, scale=mu * th ** (-1 / nu))
    np.testing.assert_allclose(stats.norm.cdf(zscore(y, (mu, sigma, nu), "GG")), ref.cdf(y), rtol=1e-10)
    assert loglik(y, tuple(np.full(9, v) for v in (mu, sigma, nu)), "GG", 0, 0, derivatives=False) == pytest.approx(ref.logpdf(y).sum())


def test_known_shift_is_recovered_once():
    """A site 10% higher and 25% wider: the refit finds that shift, not twice it, and flags about 5%."""
    y = site(2, 20000, 0.10, 0.25)
    a = cl.adjust_chart(y, CHART, "GG", method="plain")
    assert a.mu_shift == pytest.approx(0.10, abs=0.003) and a.sigma_shift == pytest.approx(0.25, abs=0.02)
    assert cl.chart_score(a, site(3, 20000, 0.10, 0.25), CHART)["flagged"].mean() == pytest.approx(0.05, abs=0.006)
    assert cl.chart_score(cl.adjust_chart(None, None, "GG", method="none"), y, CHART)["flagged"].mean() > 0.2


def test_wide_prior_is_maximum_likelihood_and_no_prior_spread_keeps_the_chart():
    y = site(4, 30, 0.05, 0.1)
    ml, eb = cl.adjust_chart(y, CHART, "GG", method="plain"), cl.adjust_chart(y, CHART, "GG", (50, 50))
    assert eb.mu_shift == pytest.approx(ml.mu_shift, abs=1e-5) and eb.sigma_shift == pytest.approx(ml.sigma_shift, abs=1e-5)
    still = cl.adjust_chart(y, CHART, "GG", (0, 0))
    assert abs(still.mu_shift) < 1e-4 and still.cutoff == pytest.approx(1.96, abs=1e-3)


def test_false_positive_rates():
    """With 10 local people: about 5% for "adjusted" and "eb", about 11% for "plain". Sites drawn from the prior."""
    g, out = np.random.default_rng(5), {"plain": [], "adjusted": [], "eb": []}
    for s in range(400):
        a, b = g.normal(0, SD[0]), g.normal(0, SD[1])
        y, new = site(1000 + s, 10, a, b), site(9000 + s, 200, a, b)
        for m in out:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = cl.adjust_chart(y, CHART, "GG", SD if m == "eb" else None, m)
            out[m].append(cl.chart_score(fit, new, CHART)["flagged"].mean())
    assert np.mean(out["adjusted"]) == pytest.approx(0.05, abs=0.012) and np.mean(out["eb"]) == pytest.approx(0.05, abs=0.008)
    assert np.mean(out["plain"]) == pytest.approx(0.11, abs=0.02) and np.std(out["eb"]) < 0.6 * np.std(out["adjusted"])


@pytest.mark.parametrize("method", ["eb", "adjusted", "plain", "shift", "none"])
def test_flag_range_and_centile_agree(method):
    y, new = site(6, 12, 0.05), site(7, 500, 0.05)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a = cl.adjust_chart(y, CHART, "GG", SD if method == "eb" else None, method)
    s, r = cl.chart_score(a, new, CHART), cl.chart_interval(a, CHART)
    np.testing.assert_array_equal(s["flagged"], (new < r["lower"]) | (new > r["upper"]))
    np.testing.assert_array_equal(s["flagged"], (s["centile"] < 0.025) | (s["centile"] > 0.975))
    assert (np.diff(s["centile"][np.argsort(new)]) >= 0).all()


def test_identity_link_moves_mu_by_an_amount():
    par = tuple(np.full(5000, v) for v in CHART.values())
    y = quantile(np.random.default_rng(8).normal(size=5000), shift(par, 0.3, 0.0, 1.0), "GG")
    a = cl.adjust_chart(y, CHART, "GG", method="plain", mu_link="identity")
    assert a.mu_shift == pytest.approx(0.3, abs=0.01)
    assert cl.site_params(a, CHART)["mu"][0] == pytest.approx(2.5 + a.mu_shift)
    assert _refit(y, par, "GG", True, unit=2.5)[0] * 2.5 == pytest.approx(a.mu_shift)


def test_units_do_not_matter():
    y = site(9, 15, 0.05)
    a, b = (cl.adjust_chart(y * k, {**CHART, "mu": 2.5 * k}, "GG", (0.12 * k, 0.1), mu_link="identity") for k in (1, 1e4))
    assert b.mu_shift / 1e4 == pytest.approx(a.mu_shift, rel=1e-7) and a.cutoff == pytest.approx(b.cutoff, rel=1e-8)


def test_warnings():
    y = site(10, 12)
    with pytest.warns(UserWarning, match="Only 4 local people"):
        cl.adjust_chart(y[:4], CHART, "GG", SD)
    with pytest.warns(UserWarning, match="plain refit flags about 11%"):
        cl.adjust_chart(y[:10], CHART, "GG", method="plain")
    with pytest.warns(UserWarning, match="vary much more than site_sd"):
        cl.adjust_chart(site(11, 40, 0, 0.7), CHART, "GG", SD)
    with pytest.warns(UserWarning, match="hardly differ in sigma, so the chart's sigma can"):
        cl.adjust_chart(y, CHART, "GG", (0.05, 0))
    with pytest.warns(UserWarning, match="stopped at its limit"):
        cl.adjust_chart(y * 1000, CHART, "GG", method="plain")
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        cl.adjust_chart(y, CHART, "GG", method="plain")                       # 12 is enough
        a = cl.adjust_chart(y, CHART, "GG", SD, age=np.arange(20, 32))
        cl.chart_score(a, y[:2], CHART, age=[20, 31])
    with pytest.warns(UserWarning, match=r"1 of 2 people are outside the ages .*\(20 to 31\)"):
        cl.chart_score(a, y[:2], CHART, age=[25, 60])


def test_errors_and_missing_values():
    y = site(12, 10)
    for bad, text in ((dict(family="NO"), "family"), (dict(method="best"), "method"), (dict(), "site_sd"), (dict(site_sd=0.1), "two numbers"),
                      (dict(site_sd=SD, level=95), "level"), (dict(site_sd=SD, params={"mu": 1, "sigma": 1}), "params needs"),
                      (dict(site_sd=SD, params={**CHART, "sigma": -2.5}), "natural scale"), (dict(site_sd=SD, y=[1.0, np.nan]), "missing"),
                      (dict(site_sd=SD, params={**CHART, "mu": [1, 2]}), "one value per person"), (dict(method="plain", y=y[:2]), "at least 3")):
        with pytest.raises(ValueError, match=text):
            cl.adjust_chart(**{"y": y, "params": CHART, "family": "GG", **bad})
    s = cl.chart_score(cl.adjust_chart(y, CHART, "GG", SD), [2.5, np.nan], CHART)
    assert np.isnan(s["centile"][1]) and np.isnan(s["z"][1]) and not s["flagged"][1] and 0 < s["centile"][0] < 1


def test_extreme_values_stay_ordered():
    a = cl.adjust_chart(site(13, 10), CHART, "GG", SD)
    s = cl.chart_score(a, [0.5, 1.0, 1.5, 2.5, 4.0, 6.0, 30.0], CHART)
    assert np.isfinite(s["z"]).all() and (np.diff(s["z"]) >= 0).all() and (np.diff(s["centile"]) >= 0).all()
