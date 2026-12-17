#!/usr/bin/env Rscript
# Base R only. Usage: Rscript analyze.R run_summary.csv output_dir [real|synthetic]
main <- function() {
  args <- commandArgs(trailingOnly = TRUE)
  if (length(args) < 2L || length(args) > 3L) {
    stop("Usage: Rscript analyze.R run_summary.csv output_dir [real|synthetic]")
  }
  source_kind <- if (length(args) == 3L) args[[3L]] else "real"
  if (!source_kind %in% c("real", "synthetic")) stop("Invalid source kind")
  infile <- args[[1L]]
  out <- args[[2L]]
  if (file.exists(out)) stop("Output directory already exists; choose a new path")
  if (!dir.exists(dirname(out))) stop("Output parent directory does not exist")
  d <- read.csv(infile, stringsAsFactors = FALSE, colClasses = "character",
                check.names = FALSE, strip.white = TRUE)
  fields <- c("seed", "arm", "exhaustiveness", "top1_rmsd_A", "best_rmsd_A",
              "seconds", "top1_score", "top1_contact_jaccard")
  if (!nrow(d) || anyDuplicated(names(d)) || !all(fields %in% names(d))) {
    stop("Empty input, duplicate headers or missing required fields")
  }
  valid_status <- function(x, okay) all(!is.na(x) & tolower(trimws(x)) %in% okay)
  if ("status" %in% names(d) && !valid_status(d$status, c("ok", "success", "complete", "completed", "passed", "0"))) {
    stop("Input includes non-success status")
  }
  for (col in intersect(c("exit_code", "returncode", "return_code"), names(d))) {
    if (!valid_status(d[[col]], "0")) stop("Input includes nonzero exit status: ", col)
  }
  for (col in setdiff(fields, "arm")) {
    d[[col]] <- suppressWarnings(as.numeric(d[[col]]))
    if (any(!is.finite(d[[col]]))) stop("Invalid or missing value in ", col)
  }
  d$arm <- toupper(trimws(d$arm))
  if (anyNA(d$arm) || !setequal(d$arm, c("A", "B")) ||
      any(d$seed != trunc(d$seed)) || any(d$exhaustiveness < 1) ||
      any(d$exhaustiveness != trunc(d$exhaustiveness))) stop("Invalid arm, seed or search budget")
  if (any(d$seconds <= 0) || any(d$top1_rmsd_A < 0) || any(d$best_rmsd_A < 0) ||
      any(d$best_rmsd_A > d$top1_rmsd_A + 1e-9) ||
      any(d$top1_contact_jaccard < 0 | d$top1_contact_jaccard > 1)) stop("Invalid duration, RMSD or Jaccard")
  if (anyDuplicated(d[c("seed", "arm")])) stop("Duplicate seed-arm combination")
  a <- d[d$arm == "A", , drop = FALSE]
  b <- d[d$arm == "B", , drop = FALSE]
  if (!setequal(a$seed, b$seed)) stop("Unpaired seed: each seed must have both A and B")
  a <- a[order(a$seed), , drop = FALSE]
  b <- b[match(a$seed, b$seed), , drop = FALSE]
  if (length(unique(a$exhaustiveness)) != 1L || length(unique(b$exhaustiveness)) != 1L ||
      a$exhaustiveness[1] >= b$exhaustiveness[1]) stop("Expected constant arm budgets with A < B")
  n <- nrow(a)
  th <- 2
  pair <- data.frame(seed = a$seed, A_exhaustiveness = a$exhaustiveness, B_exhaustiveness = b$exhaustiveness)
  for (col in fields[4:8]) {
    pair[[paste0("A_", col)]] <- a[[col]]
    pair[[paste0("B_", col)]] <- b[[col]]
    pair[[paste0("delta_B_minus_A_", col)]] <- b[[col]] - a[[col]]
  }
  pair$time_ratio_B_over_A <- b$seconds / a$seconds
  arm <- function(x) {
    top <- sum(x$top1_rmsd_A <= th)
    any <- sum(x$best_rmsd_A <= th)
    data.frame(arm = x$arm[1], exhaustiveness = x$exhaustiveness[1], seeds = n,
               threshold_A = th, top1_success_count = top, top1_success_percent = 100 * top / n,
               any_success_count = any, any_success_percent = 100 * any / n,
               median_top1_rmsd_A = median(x$top1_rmsd_A), median_best_rmsd_A = median(x$best_rmsd_A),
               median_seconds = median(x$seconds), median_top1_score = median(x$top1_score),
               median_top1_contact_jaccard = median(x$top1_contact_jaccard))
  }
  summary <- rbind(arm(a), arm(b))
  delta <- data.frame(
    source_kind = source_kind, pairs = n,
    median_paired_top1_delta_A = median(b$top1_rmsd_A - a$top1_rmsd_A),
    median_paired_best_delta_A = median(b$best_rmsd_A - a$best_rmsd_A),
    median_paired_seconds_delta = median(b$seconds - a$seconds),
    median_paired_time_ratio_B_over_A = median(pair$time_ratio_B_over_A),
    median_paired_contact_jaccard_delta = median(b$top1_contact_jaccard - a$top1_contact_jaccard),
    top1_B_better_count = sum(b$top1_rmsd_A < a$top1_rmsd_A),
    top1_equal_count = sum(b$top1_rmsd_A == a$top1_rmsd_A))
  tmp <- tempfile(".analyze-", tmpdir = dirname(out))
  if (!dir.create(tmp)) stop("Cannot stage output")
  on.exit(unlink(tmp, recursive = TRUE), add = TRUE)
  write.csv(pair, file.path(tmp, "paired_by_seed.csv"), row.names = FALSE)
  write.csv(summary, file.path(tmp, "arms_summary.csv"), row.names = FALSE)
  write.csv(delta, file.path(tmp, "paired_summary.csv"), row.names = FALSE)
  pdf(file.path(tmp, "paired_plots.pdf"), width = 11, height = 5.6, useDingbats = FALSE)
  tryCatch({
    par(mfrow = c(1, 3), mar = c(6, 4, 3, 1), oma = c(2, 0, 3, 0), las = 1,
        fg = "#213549", col.axis = "#213549", col.lab = "#213549")
    panel <- function(x, y, title, label, threshold = NULL) {
      lim <- range(c(0, x, y, threshold))
      if (lim[1] == lim[2]) lim[2] <- lim[2] + 1
      plot(NA, xlim = c(0.7, 2.3), ylim = lim, xaxt = "n", xlab = "", ylab = label,
           main = title, bty = "l")
      axis(1, at = 1:2, labels = paste(c("A", "B"), c(a$exhaustiveness[1], b$exhaustiveness[1]), sep = "\n"))
      if (!is.null(threshold)) abline(h = threshold, lty = 2, col = "#637788")
      col <- grDevices::adjustcolor(ifelse(y < x, "#117867", ifelse(y > x, "#a43d2a", "#526675")), .6)
      segments(1, x, 2, y, col = col, lwd = 1.2)
      points(rep(1, n), x, col = col, pch = 16)
      points(rep(2, n), y, col = col, pch = 16)
      points(1:2, c(median(x), median(y)), pch = 23, bg = "#f1c453", col = "#213549", cex = 1.25)
    }
    panel(a$top1_rmsd_A, b$top1_rmsd_A, "Top-ranked pose", "Crystal RMSD (Angstrom)", th)
    panel(a$best_rmsd_A, b$best_rmsd_A, "Closest reported pose", "Crystal RMSD (Angstrom)", th)
    panel(a$seconds, b$seconds, "Elapsed time", "Seconds")
    mtext(sprintf("%s | PYL2-ABA | %d paired seeds", toupper(source_kind), n),
          side = 3, outer = TRUE, line = 0.7, font = 2)
    mtext("Lines: matched seeds. Gold: arm medians. Dashes: inclusive 2 Angstrom benchmark.",
          side = 1, outer = TRUE, line = 0.25, cex = .8)
  }, finally = dev.off())
  writeLines(c(paste("source_kind:", source_kind), paste("input:", basename(infile)),
               paste("md5:", unname(tools::md5sum(infile))), R.version.string),
             file.path(tmp, "provenance.txt"))
  if (!file.rename(tmp, out)) stop("Unable to publish staged outputs")
  invisible(NULL)
}
tryCatch(main(), error = function(e) {
  message("ERROR: ", conditionMessage(e))
  quit(status = 1L, save = "no")
})
