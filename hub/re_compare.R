# hub/re_compare.R: the random-effects comparison of compare_re() (level publication).
#
# Starts from SI-4b_run_RE_VT.R (VT package v1.9.1), the waiting-times adaptation of SI-4b_run_RE_ESS.R. Runs
# compare_re() of SI-4b_compare_re_R.R (ESS S1 File, verbatim, in third_party/ess_si/SI-4_R/) on the stratum table
# of each outcome: the A-SD strata as contexts and the areas as contexts (Bryan and Jenkins 2016).
#
# Adaptations (each change from the VT program):
#   Q1. Called by hub/re_compare.py with its arguments, in place of fixed paths beside the program: the file of
#       compare_re(), the three output files, the area label, its plural and the number of areas, nAGQ, then pairs of
#       outcome alias and stratum table.
#   Q2. One stratum table per outcome of the spec, with the outcome alias, in place of the two phase tables with the
#       outcome over90; the column phase of the CSV files becomes outcome.
#   Q3. The heading of the area level names the area of the spec ("REGION LEVEL, fv (contexts = the 21 regions; ...)"
#       for VT), and the contexts column says "area" in place of "region".
# Unchanged: the calls of compare_re() with nAGQ 7, the order of the levels, the printed lines, and the values written
# to the summary and strata files.
#
# Usage: Rscript re_compare.R <compare_re file> <output.txt> <summary.csv> <strata.csv> <area> <areas> <n areas>
#        <nAGQ> <alias1> <table1> [<alias2> <table2> ...]
a <- commandArgs(trailingOnly = TRUE)
source(a[1])                                  # defines compare_re()
out <- a[2]; f_sum <- a[3]; f_str <- a[4]
A <- a[5]; Ap <- a[6]; nA <- a[7]; nagq <- as.integer(a[8])
rest <- a[-(1:8)]
tables <- setNames(rest[seq(2, length(rest), 2)], rest[seq(1, length(rest), 2)])
summ <- list(); strata <- list()
sink(out)
cat(sprintf("SI-4b (R %s, lme4 %s, glmer nAGQ = %d) from the stratum tables of the hub.\n",
            getRversion(), as.character(packageVersion("lme4")), nagq))
cat("The model is fitted in binomial form, cbind(cases, n - cases).\n\n")
for (al in names(tables)) {
  tabla <- normalizePath(tables[[al]], mustWork = TRUE)
  for (lev in c("stratum", "country")) {
    if (lev == "country") cat(sprintf("%s LEVEL, %s (contexts = the %s %s; Bryan and Jenkins 2016)\n", toupper(A), al, nA, Ap))
    else cat(sprintf("A-SD STRATA, %s\n", al))
    res <- compare_re(tabla, al, lev, nagq)
    cat("\n")
    key <- paste(al, lev)
    summ[[key]] <- data.frame(outcome = al, contexts = if (lev == "stratum") "strata" else "area",
                              tau2 = res$tau2, icc_latent = res$icc_latent, mor = res$mor, VPC_re = res$VPC_re,
                              AUC_sm = res$AUC_sm, AUC_re = res$AUC_re, compress = as.numeric(res$compress),
                              atten_mean = res$atten_mean, atten_max = res$atten_max, atten_max_n = res$atten_max_n,
                              atten_max_label = res$atten_max_label, prevalence = res$prevalence, K = nrow(res$strata))
    s <- res$strata; s$outcome <- al; s$contexts <- if (lev == "stratum") "strata" else "area"; strata[[key]] <- s
  }
}
sink()
write.csv(do.call(rbind, summ), f_sum, row.names = FALSE, fileEncoding = "UTF-8")
write.csv(do.call(rbind, strata), f_str, row.names = FALSE, fileEncoding = "UTF-8")
cat("done\n")
