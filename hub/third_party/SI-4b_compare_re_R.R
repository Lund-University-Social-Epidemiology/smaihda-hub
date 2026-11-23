# SI-4b - Comparison simple-means vs random-effects MAIHDA (R twin of smaihda compare)
# ==================================================================================
# Fits a random-intercept logistic model with no covariates (lme4::glmer, adaptive
# quadrature; melogit analogue) and reports:
#   1. latent-scale between-context variance, ICC and MOR;
#   2. the random-effects VPC on the PROBABILITY scale by simulation
#      (Method B, Goldstein, Browne and Rasbash 2002; 100,000 draws);
#   3. AUC from shrunken predictions, and the threshold classification at the
#      population prevalence (sens, spec, PPV, TP/FP/FN/TN in individuals);
#   4. per-context simple-means vs random-effects predictions: min, max, range,
#      range compression (RE/SM, %), SD (n-1 over contexts, Stata convention),
#      mean and max absolute attenuation (pp) with the n and the label of the
#      context where it is largest.
#   5. returned, not printed: the observed proportion and the shrunken
#      prediction of every context, which fig4_shrinkage_SM_vs_RE.py (SI-6)
#      draws as Figure 4.
#
# Input: the stratum table, one row per stratum and outcome with area,
# strata_sociodem_id, outcome, n and cases (cntry, if present, labels the
# contexts). The model is fitted in binomial form, cbind(cases, n - cases).
# A file of individual records (one 0/1 column per outcome) is also accepted
# and fitted row by row.
#
# Usage: Rscript SI-4b_compare_re_R.R <table.csv> <outcome> [stratum|country] [nAGQ]
#   stratum (default): the contexts are the C-SD strata; country: the countries.

suppressMessages(library(lme4))

compare_re <- function(file, outcome, level = "stratum", nagq = 7) {
  d <- read.csv(file, stringsAsFactors = FALSE)
  tabla <- all(c("outcome", "n", "cases") %in% names(d))
  if (tabla) {
    t <- d[d$outcome == outcome & d$n > 0, ]
    if (level == "country") {
      lab <- if ("cntry" %in% names(t)) t$cntry else as.character(t$area)
      t <- data.frame(area = t$area, strata_sociodem_id = 1, n = t$n, cases = t$cases, lab = lab)
      t <- aggregate(cbind(n, cases) ~ area + strata_sociodem_id + lab, data = t, FUN = sum)
    } else {
      t$lab <- if ("cntry" %in% names(t)) paste(t$cntry, t$strata_sociodem_id) else
        paste(t$area, t$strata_sociodem_id)
    }
    t <- t[order(as.numeric(t$area), as.numeric(t$strata_sociodem_id)), ]
    t$ctx <- factor(paste(t$area, t$strata_sociodem_id, sep = "|"))
    m <- glmer(cbind(cases, n - cases) ~ 1 + (1 | ctx), data = t, family = binomial,
               nAGQ = nagq, control = glmerControl(optimizer = "bobyqa"))
    n_k <- as.numeric(t$n); c_k <- as.numeric(t$cases); lab_k <- t$lab
    re_k <- as.numeric(predict(m, type = "response"))
  } else {
    d <- d[!is.na(d[[outcome]]), ]
    if (level == "country") d$strata_sociodem_id <- 1
    d$ctx <- factor(paste(d$area, d$strata_sociodem_id, sep = "|"))
    f <- as.formula(paste(outcome, "~ 1 + (1 | ctx)"))
    m <- glmer(f, data = d, family = binomial, nAGQ = nagq,
               control = glmerControl(optimizer = "bobyqa"))
    first <- !duplicated(d$ctx)
    n_k <- as.numeric(table(d$ctx)[as.character(d$ctx[first])])
    c_k <- as.numeric(rowsum(d[[outcome]], d$ctx)[as.character(d$ctx[first]), 1])
    lab_k <- if ("cntry" %in% names(d)) paste(d$cntry[first], if (level == "country") "" else d$strata_sociodem_id[first]) else
      as.character(d$ctx[first])
    re_k <- as.numeric(predict(m, type = "response"))[first]
  }
  sm_k <- c_k / n_k
  N <- sum(n_k); K <- length(n_k); prev <- sum(c_k) / N
  tau2 <- as.data.frame(VarCorr(m))$vcov[1]
  b0 <- fixef(m)[["(Intercept)"]]
  icc_lat <- tau2 / (tau2 + pi^2 / 3)
  mor <- exp(sqrt(2 * tau2) * qnorm(0.75))

  # probability-scale VPC by simulation (Method B)
  set.seed(90125)
  u <- rnorm(100000, 0, sqrt(tau2))
  pis <- plogis(b0 + u)
  VPC_re <- var(pis) / (var(pis) + mean(pis * (1 - pis)))

  # AUC from the contexts' scores, ties counted one half (the rank formula on
  # individuals, computed from the counts)
  auc_ctx <- function(s) {
    nc <- n_k - c_k; num <- 0; below <- 0
    for (v in sort(unique(s))) {
      i <- which(s == v)
      num <- num + sum(c_k[i]) * (below + 0.5 * sum(nc[i]))
      below <- below + sum(nc[i])
    }
    num / (sum(c_k) * sum(nc))
  }
  AUC_re <- auc_ctx(re_k); AUC_sm <- auc_ctx(sm_k)
  thr <- prev
  cls <- function(s) {
    h <- s >= thr
    c(TP = sum(c_k[h]), FP = sum((n_k - c_k)[h]), FN = sum(c_k[!h]), TN = sum((n_k - c_k)[!h]))
  }
  r <- cls(re_k); s <- cls(sm_k)

  SM <- c(min = min(sm_k), max = max(sm_k), range = diff(range(sm_k)), sd = sd(sm_k))
  RE <- c(min = min(re_k), max = max(re_k), range = diff(range(re_k)), sd = sd(re_k))
  compress <- if (SM["range"] > 0) 100 * RE["range"] / SM["range"] else NA
  att <- abs(sm_k - re_k)
  att_mean <- sum(att) / K; att_max <- max(att)
  att_max_n <- n_k[which.max(att)]; att_max_lab <- lab_k[which.max(att)]

  cat(sprintf("Comparison: simple-means vs random-effects MAIHDA (outcome %s)\n", outcome))
  cat(sprintf("  N = %d | A-SD strata = %d | prevalence = %.2f%% | glmer nAGQ = %d\n", N, K, prev * 100, nagq))
  cat(sprintf("  RE between-stratum variance (logit) = %.4f | latent ICC = %.2f%% | MOR = %.3f\n",
              tau2, icc_lat * 100, mor))
  cat("\nPer-stratum predictions (A-SD level):\n")
  cat(sprintf("  %-36s %12s %14s\n", "Quantity", "Simple-means", "Random-effects"))
  cat(sprintf("  %-36s %12.2f %14.2f\n", "Min predicted prevalence (%)", SM["min"] * 100, RE["min"] * 100))
  cat(sprintf("  %-36s %12.2f %14.2f\n", "Max predicted prevalence (%)", SM["max"] * 100, RE["max"] * 100))
  cat(sprintf("  %-36s %12.2f %14.2f\n", "Range of predictions (pp)", SM["range"] * 100, RE["range"] * 100))
  cat(sprintf("  %-36s %12s %14.2f\n", "Range compression (RE/SM, %)", "", compress))
  cat(sprintf("  %-36s %12.2f %14.2f\n", "SD of predictions (pp)", SM["sd"] * 100, RE["sd"] * 100))
  cat(sprintf("  %-36s %12s %14.2f\n", "Mean abs. attenuation (pp)", "", att_mean * 100))
  cat(sprintf("  %-36s %12s %14.2f   (n=%d)\n", "Max abs. attenuation (pp)", "", att_max * 100, att_max_n))
  cat("\nGeneral contextual effect (probability-scale VPC):\n")
  cat(sprintf("  %-36s %14.3f\n", "Random-effects VPC (simulation)", VPC_re * 100))
  cat("  (simple-means size-standardised VPC, uncorrected and corrected: see smaihda output)\n")
  cat("\nDiscrimination and classification at the population-prevalence threshold:\n")
  cat(sprintf("  %-36s %12s %14s\n", "Quantity", "Simple-means", "Random-effects"))
  cat(sprintf("  %-36s %12.2f %14.2f\n", "AUC (%)", AUC_sm * 100, AUC_re * 100))
  cat(sprintf("  %-36s %12.1f %14.1f\n", "Sensitivity (%)", 100 * s["TP"] / (s["TP"] + s["FN"]), 100 * r["TP"] / (r["TP"] + r["FN"])))
  cat(sprintf("  %-36s %12.1f %14.1f\n", "Specificity (%)", 100 * s["TN"] / (s["TN"] + s["FP"]), 100 * r["TN"] / (r["TN"] + r["FP"])))
  cat(sprintf("  %-36s %12.1f %14.1f\n", "PPV (%)", 100 * s["TP"] / (s["TP"] + s["FP"]), 100 * r["TP"] / (r["TP"] + r["FP"])))
  cat(sprintf("  %-36s %12d %14d\n", "Strata flagged high-risk", sum(sm_k >= thr), sum(re_k >= thr)))
  cat(sprintf("  %-36s %12s %14s\n", "TP / FP / FN / TN", paste(s, collapse = "/"), paste(r, collapse = "/")))
  cat(sprintf("  Context with the largest attenuation: %s\n", att_max_lab))
  invisible(list(tau2 = tau2, icc_latent = icc_lat, mor = mor, VPC_re = VPC_re, AUC_sm = AUC_sm,
                 AUC_re = AUC_re, compress = compress, atten_mean = att_mean, atten_max = att_max,
                 atten_max_n = att_max_n, atten_max_label = att_max_lab, prevalence = prev,
                 strata = data.frame(lab = lab_k, n = n_k, cases = c_k, p_sm = sm_k, p_re = re_k)))
}

if (sys.nframe() == 0) {
  a <- commandArgs(trailingOnly = TRUE)
  if (length(a) < 2) stop("usage: Rscript SI-4b_compare_re_R.R <table.csv> <outcome> [stratum|country] [nAGQ]")
  compare_re(a[1], a[2], if (length(a) >= 3) a[3] else "stratum", if (length(a) >= 4) as.integer(a[4]) else 7)
}
