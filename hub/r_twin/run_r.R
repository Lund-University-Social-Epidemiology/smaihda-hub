# hub/r_twin/run_r.R: the R engine on the stratum table of each outcome. Called by hub/r_twin/run.py.
#
# Starts from SI-4_run_R_VT.R (VT package v1.9.1), itself an adaptation of SI-4_run_R_ESS.R. Runs
# the S-MAIHDA R engine verbatim on each stratum table and writes its output to a file. The engine
# reads commandArgs(), which here returns this wrapper's arguments, so nothing in the engine is
# modified. After each run the point estimates are written at full precision with the engine's own
# functions, for the 8-decimal comparison with Python (hub/r_twin/compare.py).
#
# Adaptations (each change from the VT program):
#   R1. The engine is the pinned submodule, engine/r/S3_File_smaihda_R.R, whose path run.py gives as
#       the first argument, in place of the copy beside the wrapper or SMAIHDA_ENGINE_DIR.
#   R2. One stratum table per outcome of the spec, given by run.py as pairs of outcome alias and
#       path, with the outcome alias in the column outcome, in place of the two phase tables with
#       the outcome over90. The engine is sourced once per outcome table, as before once per phase.
#   R3. minn, B and seed of the locked spec are passed to the engine as its minn=, B= and seed=
#       tokens. run.py removes SMAIHDA_B, which the engine would read in place of B, from the
#       environment.
#   R4. Output files named by run.py (<ID>_R_output.txt and <ID>_R_point_estimates.csv in the output
#       folder), with the column outcome in place of phase. The first line reads "R twin (R x.y.z)"
#       in place of "SI-4 (R x.y.z)". The working directory is not changed.
# Unchanged: the engine sourced verbatim with commandArgs() replaced, the functions called after its
# run and the keys of the point estimates, written with 17 significant digits.
#
# Run: Rscript run_r.R <engine.R> <output.txt> <point_estimates.csv> <minn> <B> <seed> <alias> <table.csv> [<alias> <table.csv> ...]

a_ <- commandArgs(trailingOnly = TRUE)
if (length(a_) < 8 || (length(a_) - 6) %% 2 != 0) stop("usage: run_r.R <engine.R> <output.txt> <point_estimates.csv> <minn> <B> <seed> <alias> <table.csv> ...")
engine <- normalizePath(a_[1], mustWork = TRUE)
out_txt <- a_[2]; out_csv <- a_[3]
settings <- c(paste0("minn=", a_[4]), paste0("B=", a_[5]), paste0("seed=", a_[6]))
pairs <- a_[-(1:6)]
tables <- setNames(pairs[seq(2, length(pairs), 2)], pairs[seq(1, length(pairs), 2)])

pe <- data.frame(outcome = character(0), key = character(0), value = character(0), stringsAsFactors = FALSE)
add <- function(ph, k, v) pe[nrow(pe) + 1, ] <<- c(ph, k, format(as.numeric(v), digits = 17))

sink(out_txt)
cat(sprintf("R twin (R %s)\n", getRversion()))
for (ph in names(tables)) {
  csv <- normalizePath(tables[[ph]], mustWork = TRUE)
  commandArgs <- function(trailingOnly = FALSE) {
    if (trailingOnly) c(csv, ph, settings)
    else c("Rscript", "S3_File_smaihda_R.R", csv, ph, settings)
  }
  cat(sprintf("\n######## %s (%s)\n", ph, basename(csv)))
  source(engine)
  d0 <- read.csv(csv, stringsAsFactors = FALSE)
  cl0 <- per_cell(d0, ph)
  dd <- decompose(cl0$area, cl0$n, cl0$p); cf <- coefficients_sm(dd)
  for (k in names(cf)) add(ph, k, cf[[k]])
  add(ph, "AUC", auc_sm(cl0$n, cl0$p)); add(ph, "AUC_area", auc_area(cl0$area, cl0$n, cl0$p))
  add(ph, "AUC_s", auc_std(cl0$n, cl0$p)); add(ph, "AUC_area_s", auc_area_std(cl0$area, cl0$n, cl0$p))
  add(ph, "AUC_area_ear", auc_area_ear(cl0$area, cl0$n, cl0$p))   # v1.9.0
  tw <- three_way(cl0$area, cl0$sd, cl0$n, cl0$p)
  add(ph, "CCI", tw[["CCI"]]); add(ph, "G", tw[["G"]]); add(ph, "CMI", tw[["CMI"]])
  cl <- classify_sm(cl0$n, cl0$p, dd$grand)
  for (k in c("threshold", "n_flag", "TP", "FP", "FN", "TN", "sens", "spec", "ppv")) add(ph, k, cl[[k]])
  add(ph, "prevalence", dd$grand); add(ph, "pbar_s", dd$pbar_s); add(ph, "K_all", dd$K_all); add(ph, "K_std", dd$K_std)
  dv <- deviations_sm(cl0$area, cl0$n, cl0$ev); add(ph, "step4_sig", sum(dv$sig))
}
sink()
write.csv(pe, out_csv, row.names = FALSE)
cat("done\n")
