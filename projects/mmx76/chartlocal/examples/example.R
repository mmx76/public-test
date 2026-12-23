# Ten local healthy people, a made-up chart of mean cortical thickness (mm), and three patients. Same data as example.py.
library(chartlocal)

chart <- function(age) data.frame(mu = 2.75 - 0.005 * age, sigma = 0.04, nu = 1)   # made up: read these from your own chart

local_age <- c(21, 24, 28, 33, 37, 41, 46, 52, 58, 63)
local <- c(2.78, 2.86, 2.71, 2.74, 2.60, 2.69, 2.66, 2.52, 2.61, 2.55)

fit <- adjust_chart(local, chart(local_age), "GG", site_sd = c(0.03, 0.10), age = local_age)
fit

age <- c(30, 45, 60); thickness <- c(2.70, 2.29, 2.61)
chart_interval(fit, chart(age), age = age)
chart_score(fit, thickness, chart(age), age = age)
