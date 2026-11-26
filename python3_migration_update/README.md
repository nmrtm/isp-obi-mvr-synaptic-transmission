# Python 3.11+ migration and rat-workflow update

This folder contains the Python 3 migration and updated code for the Barros-Zulaica et al. (2019) rat workflow. The original code was written for Python 2.7/3.7 and older versions of NumPy, SciPy, h5py, Matplotlib, Seaborn, BluePyOpt, and related packages.

The updated code targets **Python 3.11 or newer** and was tested locally with **Python 3.12.5** with the rat dataset in `data/rat_L5_TTPC_2019`. It has not yet been tested on the OBI platform.

## About this update

This version combines analysis/code and migration changes. My aim was to make sure the three rat notebooks run as accurately and independently as possible, while keeping a record of which changes were mechanical migration and which could affect the analysis.

The main scope was:

- `01_trace_analysis_basics.ipynb`
- `02_noise_OU_parameters.ipynb`
- `03_TM_model_fitting.ipynb`
- The `mvr/` modules required by these notebooks
- The known problems from the original README where they affect this rat workflow

Notebooks 04–08 were not addressed. `scripts_reference/` and `notebooks/older_versions/` are reference material and were not migrated.

## Scope of the folder

This is a **changed-files-only update**, not a standalone copy of the complete project. It should be applied to the existing `MVR_CODE_NeuroMatch` folder on the drive. The original data, unchanged modules, reference scripts, and unchanged notebooks are not duplicated here.

The update mainly focused on:

- Replacing Python 2 syntax and removed package APIs.
- Replacing the removed `scipy.weave` backend.
- Updating calls to current NumPy, SciPy, h5py, Matplotlib, Seaborn, DEAP, and BluePyOpt interfaces.
- Making rat-data input and generated-output paths portable.
- Removing hidden notebook state so Notebooks 01–03 can be followed and run independently.
- Preserving the existing scientific calculations wherever possible.
- Recording analysis changes and unresolved legacy issues separately from mechanical migration.

## Change documentation

This README explains the scope, setup, validation, known-problem status, and remaining issues.

- [CHANGES.md](CHANGES.md) gives an overview of the modules and notebooks that were changed.
- [changelog.xlsx](changelog.xlsx) contains the detailed catalogue of the exact changes made and why.

## Folder structure

The final changed-files package is intended to have this structure:

```text
python3_migration_update/
├── README.md
├── CHANGES.md
├── changelog.xlsx
├── requirements.txt
├── .gitignore
│
├── mvr/
│   ├── autocorr.py
│   ├── ou.py
│   ├── ou_fit.py
│   ├── paths.py
│   ├── tm_evaluator.py
│   ├── tm_evaluator_onefreq.py
│   ├── tm_fit_ga.py
│   └── trace_analysis.py
│
└── notebooks/
    ├── 01_trace_analysis_basics.ipynb
    ├── 02_noise_OU_parameters.ipynb
    └── 03_TM_model_fitting.ipynb
```

## Applying the update

1. Start with the existing complete `MVR_CODE_NeuroMatch` folder from the shared drive.
2. Copy the updated files into the corresponding `mvr/` and `notebooks/` directories.
3. Replace the existing versions of those files when prompted.
4. Keep the existing `data/`, unchanged modules, notebooks, mechanisms, and reference files in place.
5. Install the current dependencies:

```bash
python -m pip install -r requirements.txt
```

6. Run the notebooks in order:

```text
01_trace_analysis_basics.ipynb
02_noise_OU_parameters.ipynb
03_TM_model_fitting.ipynb
```

Notebook 03 is now self-contained, this order makes the analysis easier to follow and compare with the original workflow.

## Data and output paths

No data are included in this changed-files package. The complete base project should provide the rat data at:

```text
data/rat_L5_TTPC_2019/invitro_raw.h5
```

If only the compressed file is present, unzip:

```text
data/rat_L5_TTPC_2019/invitro_raw.h5.zip
```

Notebooks 01–03 use this rat L5 TTPC dataset from Barros-Zulaica et al. (2019).

The new `mvr/paths.py` builds paths from the project directory rather than the current working directory. It validates input paths and creates output directories when required.

If the data or outputs are stored elsewhere, their locations can be overridden with:

```bash
export MVR_DATA_DIR=/path/to/data
export MVR_OUTPUT_DIR=/path/to/outputs
```

Generated outputs are written under `outputs/`. The final package should keep this directory out of version control through the root `.gitignore`.

## Known-problem status

| S No. | Known problem | Addressed | Notes |
| ---: | --- | --- | --- |
| 1 | `scipy.weave` no longer exists. `mvr/ou.py`, `mvr/autocorr.py`, and `mvr/ou_fit.py` fail to import. Rewrite the OU generator and autocorrelation with NumPy or Numba. | Yes | Replaced with Numba implementations because the legacy comments noted that the pure-NumPy versions were slow. |
| 2 | `OU_generator` was missing from `ou.py`. The recovered Python 3 implementation is stored in `mvr/ou_2021.py`. | Yes | `OU_generator()` is now defined directly in `ou.py`. `OU_generator_weave` is retained as a compatibility alias, while `ou_2021.py` remains as the recovered reference. `scripts_reference/` was intentionally not updated because it is outside the assigned scope. |
| 3 | `matplotlib.use('TkAgg')` in `mvr/trace_analysis.py` forces a desktop GUI backend and fails in headless environments. | Yes | Removed from `trace_analysis.py`. Notebook 02 uses inline plotting. |
| 4 | Hard-coded paths point to the original computer. | Partial; yes for the assigned scope | Added `mvr/paths.py` and updated Notebooks 01-03. Hard-coded paths remain in deferred notebooks and reference scripts. |
| 5 | `tm_fit_ga` relies on the module-level `EXPERIMENTAL` global and creates DEAP classes on import. | Yes | `main_ga(experimental)` now receives peaks explicitly. Toolbox creation and guarded DEAP class creation occur only when a fit is requested. |
| 6 | Several TM implementations exist: `tm_recursive`, `tm_ode`, and `compute_fitness()` in `trace_analysis`. They should be compared and one retained. | No | The implementations have not yet been systematically compared or reduced to one canonical version. |
| 7 | `trace_analysis.savitzky_golay()` can be replaced by `scipy.signal.savgol_filter()`. | Partial | The unused incompatible helper is disabled, and `scipy.signal.savgol_filter()` is documented as its replacement. No active migrated module or notebook calls it. |
| 8 | The Allen notebooks use CSV files exported from an older database version and should load data with `aisynphys`. | Out of scope | The current scope is the Barros-Zulaica rat workflow. The Allen workflow will be handled later. |

## Functions without active callers in the migrated workflow

The following functions have no active call sites in Notebooks 01-03 or the active `mvr/` modules used by those notebooks. This does **not** prove that they are unused by every external script, so they were retained for compatibility and reference.

| **Module** | **Unused functions (in the other modules/notebooks migrated)** |
| --- | --- |
| `trace_analysis.py` | `cropping()`, `cv_deconv()` |
| `trace_analysis.py` | `savitzky_golay()` - disabled/commented legacy helper with no active callers |
| `autocorr.py` | `autocorr_slow()`, `myacorr()` |
| `ou.py` | `shot_noise_generator()`, `v_solver()`, `OU_generator_threshold()`, `OU_generator_slow()`, `OU_generator_slow1()` |
| `ou_fit.py` | `ou_test()`, `ou_test_vitro()`, `ou_test_silico_NAT()`, `horizontal_stack()` |

## Validation performed

The update was tested locally with Python 3.12.5. Testing on the OBI platform is still pending.

- Notebook 01 runs through the main migrated rat-analysis workflow. The failure analysis remains unresolved and has not been scientifically validated.
- Notebook 02 runs without saved errors and reproduces approximately τ = 28.23 ± 3.50 ms and σ = 0.218 ± 0.102 mV.
- Notebook 03 runs sequentially without saved errors, and both the GA and BluePyOpt fitting sections execute.
- The six distribution plots in Notebook 03 match the legacy plots in data, bins, colours and grouping.
- The legacy Notebook 03 contains no saved GA or BluePyOpt fitting outputs. The current GA result agrees closely with the saved rat-c14 result in legacy Notebook 01, allowing for stochastic variation. No same-rat legacy BluePyOpt output exists for direct comparison.
- The later distribution plots use hard-coded legacy summary values rather than values generated from the current c14 fit.

These checks show that the migrated workflow is operational, but they do not constitute complete scientific validation of every analysis.

### Comparison with available legacy outputs

The verification labels below refer to the available legacy evidence:

- **Yes**: the migrated results reproduce the available legacy numerical targets or outputs.
- **Partial**: the available outputs agree, but some legacy outputs are missing or a documented analysis issue remains.
- **No**: a migrated result directly contradicts a valid legacy reference.

Unavailable legacy outputs are not treated as failed verification. A **Partial** result means that the available comparisons agree, but complete output-to-output validation is not possible or a known analysis issue remains.

| Notebook | Legacy source | Verification | Notes |
| --- | --- | :---: | --- |
| `01_trace_analysis_basics.ipynb` | `MVR_CODE/UsingAnalyzeTrace.ipynb` | Partial | The c2 trace, recovery peak and fitted curve visually match the corresponding legacy plots. The c14 TM fit also closely reproduces the legacy U, D, fitness and fitted-curve pattern, allowing for stochastic GA variation and the intentional change from five-point to nine-point fitness. The τmem display currently contains a unit issue: the fitted c2 value was  approximately 29.72 ms but this output shows 2.97 ms. The failure analysis remains unresolved, while the first-EPSP and CV sections have no saved legacy outputs for direct comparison. The current τmem example also analyses only c2, whereas the saved legacy notebook processed all listed connections. |
| `02_noise_OU_parameters.ipynb` | `MVR_CODE/ExtractNoiseParam.ipynb` | Yes | The migrated notebook processes all 33 expected rat connections and reports τ = 28.23 ± 3.50 ms and σ = 0.218 ± 0.102 mV. These reproduce the retained legacy calibration targets of approximately 28.23 ms and 0.22 mV. The legacy notebook has no successful saved plots or numerical outputs because it stops at the removed `scipy.weave` import, so direct image comparison is unavailable. The current plots are populated and the modern plotting and autocorrelation replacements behave as intended. |
| `03_TM_model_fitting.ipynb` | `MVR_CODE/TM_Model_Fitting.ipynb` | Partial | All six distribution plots reproduce the legacy data, bins, counts, colours and grouping, and their printed summary values match exactly. The GA fit closely reproduces the available legacy rat-c14 result; small parameter differences are expected because the GA is stochastic. The legacy Notebook 03 contains no saved GA or BluePyOpt fitting outputs, and no same-rat legacy BluePyOpt reference exists. The current BluePyOpt section therefore runs successfully but cannot be claimed as an exact legacy-output reproduction. |

## Issues to be addressed

1. **Inconsistent quote style**

   Single and double quotes are mixed throughout the files, mixed between the legacy and updated code sections. This does not affect execution, but it is inconsistent code hygiene and should be standardised during a later cleanup.

2. **Legacy commented-out code**

   Several files still contain old or commented-out code. Most of it was kept during migration for comparison and reference, but it should be reviewed once the updated workflow has been confirmed.

3. **TM implementation comparison**

   `compute_fitness()` now evaluates all nine experimental peaks rather than five selected peaks. This still needs to be systematically compared with `tm_recursive` and `tm_ode` before deciding whether one implementation should be retained as the canonical version.

4. **Failure analysis in Notebook 01**

   The failure calculation still needs investigation. The current module normalises `SW[3000:]` and then tries to calculate noise from `norm_sweep[3000:STIM_TIMES[0] - 50]`. With the rat stimulus times, this becomes the empty slice `[3000:950]`, so the noise estimate becomes `NaN` and the resulting zero-failure counts are not reliable.

   The notebook contains an exploratory alternative, but this has not yet been validated as the final correction. The single-sweep first-EPSP amplitudes should be compared with the baseline noise and the original saved notebook output before changing the module-level implementation.

## Deferred work

The following are not part of the current rat-workflow update:

- Hunt and Allen Notebooks 04-06.
- Notebook 07 parameter-distribution work.
- Notebook 08 and its unavailable simulation inputs.
- `scripts_reference/`.
- `notebooks/older_versions/`.
- Migration of the Allen workflow to `aisynphys`.
- Full comparison and consolidation of the three TM implementations.
- Complete scientific validation of the Notebook 01 failure analysis.


## Files not included

The changed-files package does not duplicate:

- Original datasets.
- Unchanged `mvr` modules.
- Deferred Notebooks 04-08.
- `scripts_reference/` or `notebooks/older_versions/`.
- Experimental notebooks such as `tests_.ipynb` and `updated_01_trace_analysis_basics.ipynb`.
- The legacy comparison folder.
- Generated figures and notebook test outputs.
- `__pycache__/`, `.pyc`, `.DS_Store`, or IDE configuration files.

