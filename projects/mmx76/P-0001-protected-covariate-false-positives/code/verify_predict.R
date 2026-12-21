# Check the controls-only fit-then-apply step (combat.py fit + apply) against
# ComBatFamily's comfam() and predict.comfam(), on simulated data.
# Usage: Rscript verify_predict.R PATH_TO_ComBatFamily/R/comfam.R OUT_DIR
args <- commandArgs(trailingOnly = TRUE)
source(args[1])
set.seed(1)
n <- 600; V <- 20; S <- 5
bat <- factor(sample(0:(S - 1), n, replace = TRUE))
age <- runif(n, 5, 22); sex <- rbinom(n, 1, 0.5); case <- rbinom(n, 1, 0.3)
b <- as.integer(bat) - 1
Y <- matrix(rnorm(n * V), n, V) * (1 + 0.3 * b) + matrix(rnorm(S * V), S, V)[b + 1, ] + 0.1 * age + 5
covar <- data.frame(age = age, sex = sex)
ctrl <- case == 0
fit <- comfam(Y[ctrl, ], bat[ctrl], covar[ctrl, ], lm, y ~ age + sex)
pred <- predict.comfam(fit, Y, bat, covar)
write.csv(data.frame(Y, batch = b, age = age, sex = sex, case = case), file.path(args[2], "verify_in.csv"), row.names = FALSE)
write.csv(pred$dat.combat, file.path(args[2], "verify_out_comfam.csv"), row.names = FALSE)
