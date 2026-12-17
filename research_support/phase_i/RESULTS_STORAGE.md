# Large aggregate tables

All tables are losslessly compressed. To reconstruct split files, concatenate the specified binary parts in numerical order, then decompress. The primary forward prediction table is retained as a single gzip file.

- `frozen_predictions.csv.gz` — assembled SHA-256 `e2874a3986f4706ca958a3fe1f93d978ee22e9ba51659e982c046234a136287f`. From results/: `cat frozen_predictions.csv.gz.part000 frozen_predictions.csv.gz.part001 frozen_predictions.csv.gz.part002 frozen_predictions.csv.gz.part003 frozen_predictions.csv.gz.part004 frozen_predictions.csv.gz.part005 > frozen_predictions.csv.gz`
- `mixture_tv_cells.csv.gz` — assembled SHA-256 `afd49b55dc554a05b49b8271bc1d1ec2ffa1c39be3349e7dc742606d861d381d`. From results/: `cat mixture_tv_cells.csv.gz.part000 mixture_tv_cells.csv.gz.part001 mixture_tv_cells.csv.gz.part002 > mixture_tv_cells.csv.gz`
- `mixtures.csv.gz` — assembled SHA-256 `7c797f8a90f9598399f20b6cb58badfbb60cfea9dcc9d2ab815886fc313b4383`. From results/: `cat mixtures.csv.gz.part000 mixtures.csv.gz.part001 mixtures.csv.gz.part002 mixtures.csv.gz.part003 mixtures.csv.gz.part004 mixtures.csv.gz.part005 mixtures.csv.gz.part006 > mixtures.csv.gz`
- `nll_cells.csv.gz` — assembled SHA-256 `58ddb9ede3cad353c5b2334014356defdb108b977d41523e681328d94aefd926`. From results/: `cat nll_cells.csv.gz.part000 nll_cells.csv.gz.part001 nll_cells.csv.gz.part002 > nll_cells.csv.gz`
- `responses.csv.gz` — assembled SHA-256 `39e97992ff0c48da611896d034a1d9b695307a4938f3887d9ce48340f0a8186b`. From results/: `cat responses.csv.gz.part000 responses.csv.gz.part001 responses.csv.gz.part002 responses.csv.gz.part003 responses.csv.gz.part004 > responses.csv.gz`
- `shapes.csv.gz` — assembled SHA-256 `502a476f244d9828a2f0c8ca681dc10cb682cee4b556031fd3ed9768ef207398`. From results/: `cat shapes.csv.gz.part000 shapes.csv.gz.part001 shapes.csv.gz.part002 shapes.csv.gz.part003 shapes.csv.gz.part004 > shapes.csv.gz`
