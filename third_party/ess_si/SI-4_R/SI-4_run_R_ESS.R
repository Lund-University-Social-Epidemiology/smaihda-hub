# SI-4 (ESS). Runs the S-MAIHDA R engine v1.10.0 verbatim on the published stratum
# table and writes its output to a file. The engine reads commandArgs(), which here
# returns this wrapper's arguments, so nothing in the engine is modified.
# The engine, S3_File_smaihda_R.R v1.10.0, is the R implementation published with
# the methodological paper (v1.9.0) with one addition, the option of survey
# weights, which is not used here; without weights it gives the v1.9.0 numbers.
# The package ships it next to this wrapper;
# SMAIHDA_ENGINE_DIR points to another copy.
find_engine <- function(fname = "S3_File_smaihda_R.R") {
  env <- Sys.getenv("SMAIHDA_ENGINE_DIR")
  if (nzchar(env)) return(file.path(env, fname))
  a <- commandArgs(trailingOnly = FALSE)
  here <- dirname(normalizePath(sub("^--file=", "", a[grep("^--file=", a)])[1]))
  own <- file.path(here, fname)
  if (file.exists(own)) return(own)
  stop("S-MAIHDA engine not found. Put ", fname, " next to this script or set SMAIHDA_ENGINE_DIR.")
}

# The engine reads commandArgs(trailingOnly = TRUE); this wrapper supplies the
# ESS stratum table and the three outcomes, and locates the table relative to itself
# so that the working directory does not matter.
a <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", a[grep("^--file=", a)])[1]))
csv <- normalizePath(file.path(here, "..", "SI-7_Data", "ESS_tabla_estratos_n_casos.csv"), mustWork = TRUE)
# The engine is located before commandArgs() is replaced below, since find_engine()
# reads the real command line to find this wrapper and the engine next to it.
engine <- find_engine()
commandArgs <- function(trailingOnly = FALSE) {
  if (trailingOnly) c(csv, "salud_mala", "salud_regular_mala", "limitacion")
  else c("Rscript", "S3_File_smaihda_R.R", csv, "salud_mala", "salud_regular_mala", "limitacion")
}
setwd(here)

sink("SI-4_ESS_output.txt")
source(engine)
sink()
cat("done\n")
