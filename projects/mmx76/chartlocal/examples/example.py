"""Ten local healthy people, a made-up chart of mean cortical thickness (mm), and three patients. Same data as example.R."""
import chartlocal as cl


def chart(age):                                    # made up: read these from your own chart, for each person's age and sex
    return {"mu": [2.75 - 0.005 * a for a in age], "sigma": 0.04, "nu": 1.0}


local_age = [21, 24, 28, 33, 37, 41, 46, 52, 58, 63]
local = [2.78, 2.86, 2.71, 2.74, 2.60, 2.69, 2.66, 2.52, 2.61, 2.55]

fit = cl.adjust_chart(local, chart(local_age), "GG", site_sd=(0.03, 0.10), age=local_age)
print(fit)

age, thickness = [30, 45, 60], [2.70, 2.29, 2.61]
print(cl.chart_interval(fit, chart(age), age=age))
print(cl.chart_score(fit, thickness, chart(age), age=age))
