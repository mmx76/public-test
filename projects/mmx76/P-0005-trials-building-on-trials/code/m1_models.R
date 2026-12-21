# P-0005 M1, H2 and H3: mixed-effects logistic regression of citation on log2 citable trials and publication year,
# adjusted for phase, industry sponsor and log2 reference count, random intercepts for index report and question.
# Usage: Rscript m1_models.R pairs.tsv label nAGQ
suppressMessages(library(lme4))
a <- commandArgs(TRUE); d <- read.delim(a[1], quote = "", na.strings = character(0))
d$l2k <- log2(d$k); d$l2ref <- log2(d$nref); d$yr <- d$year - 2015
d$phase <- relevel(factor(d$phase), ref = "NA")
t0 <- Sys.time()
m <- glmer(cited ~ l2k + yr + phase + industry + l2ref + (1 | index) + (1 | question), data = d, family = binomial,
           nAGQ = as.integer(a[3]), control = glmerControl(optimizer = "bobyqa", calc.derivs = FALSE))
s <- coef(summary(m)); ci <- confint(m, parm = c("l2k", "yr"), method = "Wald")
for (p in c("l2k", "yr")) cat(sprintf("%s\t%s\tOR\t%.4f\tci\t%.4f\t%.4f\tz\t%.3f\tp\t%.3g\n", a[2], p, exp(s[p, 1]),
    exp(ci[p, 1]), exp(ci[p, 2]), s[p, 3], s[p, 4]))
cat(sprintf("%s\tn\t%d\tindex\t%d\tquestions\t%d\tsec\t%.0f\tsingular\t%s\tconv\t%s\n", a[2], nrow(d), length(unique(d$index)),
    length(unique(d$question)), as.numeric(difftime(Sys.time(), t0, units = "secs")), isSingular(m),
    paste(m@optinfo$conv$lme4$messages, collapse = ";")))
print(round(cbind(OR = exp(s[, 1]), p = s[, 4]), 4))
