# The Worker Race: Did Workers Displaced from AI-Exposed Occupations Fall Behind after ChatGPT?

Code, derived results and paper sources for the working paper "The Worker Race: Did Workers Displaced from AI-Exposed Occupations Fall Behind after ChatGPT?" by Marek Kolodziej (version 3.6, 2026).

- Paper (SSRN): https://ssrn.com/abstract=7805218 (DOI 10.2139/ssrn.7805218)
- Working-paper PDF: [`working-paper/the_worker_race.pdf`](working-paper/the_worker_race.pdf), a copy for convenience; the canonical version is on SSRN (abstract 7805218).
- Archive (Zenodo): https://doi.org/10.5281/zenodo.24994947 (version 3.6; all versions: https://doi.org/10.5281/zenodo.24994946)

## How to cite

Kolodziej, Marek (2026). "The Worker Race: Did Workers Displaced from AI-Exposed Occupations Fall Behind after ChatGPT?" Working paper. Code and data: https://github.com/mkolod/worker-race. See `CITATION.cff`.

## Repository map

- `worker_race/paper/`: paper and supplement LaTeX sources, `make_tables.py` (tables from the stored results), tables and bibliography
- `worker_race/popsci/`: plain-language version
- `worker_race/analysis/`: analysis scripts, the stored results (`findings*.yaml`, JSON, CSV) and `METHODS.md` where present
- `worker_race/figures/`: figures used in the paper
- `src/ailabor/`: the Python package (ingest, build, analysis modules this paper uses)
- `config/`: preregistered settings and data-source definitions; `preregistration/`: the frozen analysis plan
- `R/`: R cross-checks; `tests/`: unit, estimator and cross-check tests (tests/crosscheck, tests/estimators, tests/unit)
- `WITHHELD.json`: files left out of every commit, with checksums

## Requirements and setup

Python 3.12 with [uv](https://docs.astral.sh/uv/); R 4.x with renv for the R cross-checks; [tectonic](https://tectonic-typesetting.github.io/) for the PDFs.

The plain-language version uses the font Source Sans 3 (SIL Open Font License 1.1; Google Fonts or github.com/adobe-fonts/source-sans). Install it as a user font before building `popsci/popsci.tex`; it does not compile without it. The paper and supplement need no extra font.

```bash
uv sync --locked --extra dev
```

## Reproduce

```bash
uv run pytest tests -q                       # tests that need raw data skip when it is absent
cd worker_race/paper && uv run python make_tables.py  # tables from the stored results
tectonic -X compile paper.tex && tectonic -X compile supplement.tex
cd ../popsci && tectonic -X compile popsci.tex
```

The full analysis needs the raw source data (see Data); `config/sources.yaml` lists each source and its URL.

## Data

Raw data are not redistributed here. Each source is listed in `config/sources.yaml` with its URL and terms; the ingest
modules in `src/ailabor/ingest/` fetch or read them into `data/` (not tracked). The stored results in `worker_race/analysis/` are
derived aggregates. Data follow each source's own terms.

## Withheld files

7 paths are left out of every commit (internal review material). `WITHHELD.json` lists each path and its sha256.

## Licence

Code under the MIT License; paper text, figures, tables and documentation under CC BY 4.0. Both are in `LICENSE`.

## AI assistance

AI disclosure: the author used an AI assistant (Claude, Anthropic) for coding and drafting and reviewed all content, for which the author is responsible.
Some external reviews of drafts were obtained with ChatGPT (OpenAI).
