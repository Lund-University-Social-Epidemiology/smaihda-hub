# SI-4b (ESS). Runs the random-effects comparison of SI-4b_compare_re_R.R from the
# published stratum table: the three outcomes with the C-SD strata as contexts,
# and poor or very poor health with the country as context (Bryan and Jenkins 2016).
# Writes SI-4b_RE_output.txt next to this script.
a <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", a[grep("^--file=", a)])[1]))
source(file.path(here, "SI-4b_compare_re_R.R"))   # defines compare_re()
tabla <- normalizePath(file.path(here, "..", "SI-7_Data", "ESS_tabla_estratos_n_casos.csv"), mustWork = TRUE)
out <- file.path(here, "SI-4b_RE_output.txt")
sink(out)
cat(sprintf("SI-4b (R %s, lme4 %s, glmer nAGQ = 7) from the stratum table ESS_tabla_estratos_n_casos.csv.\n",
            getRversion(), as.character(packageVersion("lme4"))))
cat("The model is fitted in binomial form, cbind(cases, n - cases).\n\n")
for (oc in c("salud_mala", "salud_regular_mala", "limitacion")) {
  compare_re(tabla, oc, "stratum", 7)
  cat("\n")
}
cat("COUNTRY LEVEL (contexts = the 24 countries; Bryan and Jenkins 2016)\n")
compare_re(tabla, "salud_mala", "country", 7)
sink()
cat("done\n")
