# Changes

This version combines Python/package migration work with targeted code and analysis corrections for the Barros-Zulaica et al. (2019) rat workflow. The primary aim was to make Notebooks 01–03 run as accurately and independently as possible on Python 3.11 or newer. The updated workflow was tested locally with Python 3.12.5 and the rat dataset in `data/rat_L5_TTPC_2019`.

The work includes Python 2-to-3 syntax updates, replacements for removed or deprecated package APIs, portable input/output paths, corrections to broken function calls and hidden notebook state, and selected analysis corrections needed to reproduce the expected rat results. Scientific or analysis changes are identified separately from mechanical migration changes.

For the detailed, filterable catalogue, see the [changelog](changelog.xlsx). The workbook records the exact original and current code, change type, and rationale for every module and notebook reviewed. Its tables can be filtered to inspect the changes made.

The main migration scope was:

- `01_trace_analysis_basics.ipynb`
- `02_noise_OU_parameters.ipynb`
- `03_TM_model_fitting.ipynb`
- The `mvr/` modules required by these notebooks

## Module summary

| Module | Changes | Summary |
| --- | --- | --- |
| `__init__.py` | No | Unchanged; no migration update was required. |
| `autocorr.py` | Yes | Replaced removed `scipy.weave` loops with Numba implementations and retained `autocorr_weave = autocorr_numba` for legacy compatibility. `autocorr_slow()` and `myacorr()` currently have no active callers. |
| `hunt_data.py` | No | Unchanged and outside the current rat-workflow scope. |
| `ks2d.py` | No | Unchanged; no Python migration update was required. |
| `ou.py` | Yes | Replaced active `scipy.weave` code with Numba-compiled helpers, restored `OU_generator()`, retained the legacy compatibility alias, and replaced `xrange` with `range`. Several public/reference utilities currently have no active callers but were retained. |
| `ou_2021.py` | No | Unchanged; retained as the recovered pure-NumPy OU-generator reference. |
| `ou_fit.py` | Yes | Migrated autocorrelation calls to `autocorr_numba()`, corrected modern NumPy scalar extraction, and changed `ou_test_vitro_NAT()` from `np.correlate()` to the mean-centred Numba autocorrelation used to reproduce the expected rat noise parameters. |
| `tm_evaluator.py` | Yes | Replaced `xrange`, removed an unused import, and added the BluePyOpt evaluator compatibility method required by the current API. |
| `tm_evaluator_onefreq.py` | Yes | Replaced `xrange` and added the current BluePyOpt evaluator compatibility method. |
| `tm_fit_ga.py` | Yes | Removed the module-level `EXPERIMENTAL` global, made experimental peaks an explicit argument, and moved guarded DEAP class and toolbox creation into `build_toolbox()`. |
| `tm_ode.py` | No | Unchanged; no migration update was required. |
| `tm_recursive.py` | No | Unchanged; no migration update was required. |
| `trace_analysis.py` | Yes | Removed the forced `TkAgg` backend and deprecated NumPy APIs; corrected broken TM function calls and tau-fit parameterisation; disabled the unused incompatible Savitzky–Golay helper; and repaired several API mismatches. `compute_fitness()` now evaluates all nine experimental peaks rather than five selected peaks; this is an analysis change, not only migration. The legacy `Failures()` baseline-window issue remains documented and unresolved. |
| `paths.py` | New | Adds project-relative input/output handling with `MVR_DATA_DIR` and `MVR_OUTPUT_DIR` overrides. Input paths are validated and output directories are created when required. |

## Notebook summary

| Notebook | Changes | Summary |
| --- | --- | --- |
| `01_trace_analysis_basics.ipynb` | Yes | Migrated Python 2 syntax and deprecated h5py access, added portable rat-data loading, corrected analysis-function calls and trace dimensions, removed the mispassed `pre_AP`, corrected displayed units, supplied the complete peak-extraction API, passed TM fitting data explicitly, used the real nine-stimulus rat intervals, and corrected result collection and plotting dimensions. Exploratory failure-analysis code was added, but the original module-level `Failures()` issue remains unresolved. |
| `02_noise_OU_parameters.ipynb` | Yes | Removed the forced GUI backend, added portable rat-data loading, corrected the undefined silico/in-vitro path, migrated dictionary iteration and h5py access, improved trace plotting, and replaced deprecated Seaborn plotting. Saved results report τ = 28.23 ± 3.50 ms and σ = 0.218 ± 0.102 mV. |
| `03_TM_model_fitting.ipynb` | Yes | Made the notebook self-contained for the rat dataset by adding data loading, rat parameters, preprocessing, deconvolution, normalization, and peak extraction. Migrated the GA interface, calculated model peaks explicitly, corrected the rat plotting axes, integrated current BluePyOpt support, and saved distinct GA and BluePyOpt figures through portable output paths. |
| `04_Hunt_human_synapses_analysis.ipynb` | No | out of scope. |
| `05_Allen_TM_fitting.ipynb` | No | out of scope. |
| `06_Allen_results_tables.ipynb` | No | out of scope. |
| `07_TM_parameter_distributions.ipynb` | No | out of scope. |
| `08_NRRP_from_CV.ipynb` | No | out of scope.  |
| `notebooks/older_versions/` | No | out of scope. |
