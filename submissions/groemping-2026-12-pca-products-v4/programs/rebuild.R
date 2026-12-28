## Rebuilds the seven arrays of this folder and compares them with the files.
## From this folder: Rscript programs/rebuild.R ../../table/arrays
## Needs the R package CAs. Checked with version 0.25.2.
library(CAs)
dir <- commandArgs(TRUE)[1]
sizes <- list(c(36, 89, 48, 433), c(37, 95, 49, 458), c(38, 99, 50, 474), c(39, 106, 51, 507),
              c(40, 171, 52, 826), c(41, 176, 53, 847), c(42, 183, 54, 876))
for (x in sizes) {
  D <- unname(as.matrix(read.table(file.path(dir, sprintf("CA_%d_2_%d_4.txt", x[1], x[2])))))
  P <- unname(as.matrix(productPCA(CA_to_PCA(D), SCA_Bose(4))))
  S <- unname(as.matrix(read.table(sprintf("CA_%d_2_%d_4.txt", x[3], x[4]))))
  cat(sprintf("CA(%d; 2, %d, 4)", x[3], x[4]), if (identical(dim(P), dim(S)) && all(P == S)) "same" else "DIFFERENT", "\n")
}
