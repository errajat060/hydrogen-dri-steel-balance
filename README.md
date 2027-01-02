# How much electricity does iron from hydrogen need?

**Rajat Kumar**, M.Sc. student in Power Engineering, BTU Cottbus-Senftenberg

**Portfolio and contact:** [Energy modelling projects](https://github.com/errajat060/energy-modelling-projects) · [Website](https://errajat060.github.io/energy-modelling-projects/) · [LinkedIn](https://www.linkedin.com/in/rajat-k-914028201/) · [ResearchGate](https://www.researchgate.net/profile/Rajat-Kumar-88) · [ORCID](https://orcid.org/0009-0009-8115-8099)

<a href="https://errajat060.github.io/energy-modelling-projects/#watch-hydrogen-dri-steel-balance"><img src="https://errajat060.github.io/energy-modelling-projects/scenes/hydrogen-dri-steel-balance.svg" width="560" alt="Moving drawing. Iron ore falls from the top. Hydrogen rises from below. Hydrogen takes the oxygen out of the ore. The result is steam instead of CO₂. 1000 kg of ore give 598 kg of iron."></a>

**[Watch how it works in three steps](https://errajat060.github.io/energy-modelling-projects/#watch-hydrogen-dri-steel-balance)** · [Interactive hub with all projects and case studies](https://errajat060.github.io/energy-modelling-projects/hub/)

**Read this study on one page:** [English](https://errajat060.github.io/hydrogen-dri-steel-balance/) · [Deutsch](https://errajat060.github.io/hydrogen-dri-steel-balance/de/) · [Italiano](https://errajat060.github.io/hydrogen-dri-steel-balance/it/). The page can also read itself aloud.

**A real project on this topic:** [the SALCOS steel project in Salzgitter](https://errajat060.github.io/energy-modelling-projects/hub/#case-salcos). It belongs to other companies. My case study has the published facts, sources and one calculation.

[![Tests](https://github.com/errajat060/hydrogen-dri-steel-balance/actions/workflows/tests.yml/badge.svg)](https://github.com/errajat060/hydrogen-dri-steel-balance/actions/workflows/tests.yml)
[![Animated page](https://img.shields.io/badge/open-animated%20page-d9730d)](https://errajat060.github.io/hydrogen-dri-steel-balance/)
[![Paper: PDF](https://img.shields.io/badge/paper-PDF-b31b1b)](paper/paper.pdf)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-green)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--8115--8099-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0009-8115-8099)
[![Portfolio](https://errajat060.github.io/energy-modelling-projects/badge.svg)](https://errajat060.github.io/energy-modelling-projects/)

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](dri_balance.py)
[![MATLAB](https://img.shields.io/badge/MATLAB-e16737)](matlab)

An independent educational model of hydrogen reduction of hematite to iron. It calculates material flows for a batch and an illustrative electricity requirement for hydrogen production and electric heating. Compare hydrogen-utilization scenarios without installing third-party packages.

**Not validated against experiments or plant data.** Inputs and outputs are illustrative, not measurements, forecasts, commercial designs, or results from the source. This is not a stainless-steel model, a complete plant energy balance, or a demonstration of commercial feasibility.

![Animated chart: products of 1000 kg of ore, and electricity per batch against the share of hydrogen that reacts](figures/animation.gif)

*`python animate.py` draws this figure from the model. It needs Matplotlib.*

**Skills shown here:** chemical mass balances, electricity demand of a process, scenario comparison, the same model in Python and MATLAB, automated tests.

## New to the topic? Start here

Iron ore is iron bound to oxygen. Steelmakers usually remove the oxygen with carbon, which makes CO2. Hydrogen can do it too and leaves water. This model counts the materials and the electricity for one batch of ore.

**Guess first:** What needs more electricity: making the hydrogen or heating the process?

<details>
<summary>Show the answer</summary>

Making the hydrogen. In the default case it takes 2313 of 2980 kWh, about 78 %.

</details>

## Results

| Share of the hydrogen that reacts | Iron, kg | Hydrogen fed, kg | Electricity, kWh per batch |
|---:|---:|---:|---:|
| 50 % | 598 | 64.8 | 3905 |
| 70 % | 598 | 46.3 | 2980 |
| 90 % | 598 | 36.0 | 2466 |

One batch is 1000 kg of ore. Unused hydrogen is not recycled in this model, so using it better saves a lot of electricity.

These numbers come from the example in this repository, not from a real plant.

The [short paper](paper/paper.pdf) (PDF, two pages and code) explains the method, the results and the limits. It is not peer reviewed.

## Run it

Requires Python 3.9 or newer; only the standard library is used.

```bash
python3 dri_balance.py
python3 dri_balance.py --scenarios
python3 dri_balance.py --ore-kg 1000 --conversion 0.8 --hydrogen-utilization 0.6
python3 -m unittest discover -s tests -v
```

`--help` lists all inputs. Scenario mode prints CSV for utilization 0.50, 0.70 and 0.90; it replaces any supplied `--hydrogen-utilization` value, while all other settings remain as supplied. Values in the default output are kg per batch or kWh per batch, as indicated by their names. Redirect scenario output to a CSV file if desired. There is no optimization problem here, so no numerical solver is used.

### MATLAB

An independent MATLAB implementation uses the same input names, defaults, equations, and output units. From the project directory, run:

```bash
/Applications/MATLAB_R2026b.app/bin/matlab -singleCompThread -batch "addpath('matlab'); verify_balance; disp(dri_balance(struct('conversion', 0.8, 'hydrogen_utilization', 0.6)))"
```

The command requires `python3` on `PATH` and compares all output fields for default and edge cases, as well as checking invalid inputs. It ran with MATLAB R2026b: five cases matched Python and five invalid inputs were rejected. Within MATLAB, call `dri_balance` with no arguments or a scalar struct of input overrides. MATLAB requires its own installation and license; neither MATLAB nor a numerical solver is a Python dependency. Cross-implementation agreement checks calculations, not real-world validity.

## Model and boundaries

The idealized overall reaction is Fe2O3 + 3 H2 -> 2 Fe + 3 H2O. The feed is hematite plus inert gangue. A specified fraction of hematite reacts completely to iron; the rest stays as hematite. The hydrogen utilization is hydrogen reacted divided by hydrogen fed to the reactor when the feed is nonzero. If no hydrogen reacts, the model assumes no hydrogen feed and the resulting ratio is undefined. All unused hydrogen leaves the boundary; no recycling, recovery, side reactions, carbon, alloying, partial oxides, or other iron losses are modeled. Water product is reaction water only, not the electrolyzer water requirement. The solid product contains iron, unreacted hematite and gangue; it is not pure steel.

Iron, oxygen, and hydrogen are conserved by the reaction. The batch mass balance is ore + H2 feed = iron + unreacted hematite + gangue + water + H2 out. Molar masses use Fe = 55.845, O = 15.999 and H = 1.008 kg/kmol (rounded conventional atomic weights); compound masses are computed consistently.

Electricity accounting assumes all reactor-feed hydrogen is made on site: H2 feed times a specified electrolysis electricity intensity, plus delivered process heat divided by electric-heater efficiency. The process heat input is an **assumed aggregate demand**, not a calculated reaction enthalpy or temperature-dependent heat balance. It scales with ore feed, not conversion, and therefore remains nonzero at zero conversion if ore and heat intensity are nonzero. Do not separately add reaction heat to this number without revising the assumption. This excludes auxiliaries, compression, gas handling, melting, heat recovery and the energy for producing ore. Electricity is not a closed thermodynamic energy balance.

The output `hydrogen_feed_lhv_kwh` uses an assumed H2 lower heating value (LHV) of 33.33 kWh/kg, for reference only. A [DOE-hosted NREL presentation](https://www.energy.gov/sites/default/files/2021-05/8-jacobthorson-nrelhydrogenslides.pdf) (Jacob Thorson, 2021, slide 9) gives approximate LHV and higher heating value (HHV) figures of 33.3 and 39.4 kWh/kg respectively. The model's value rounds to the cited LHV; its extra displayed precision is an assumption, not supported by that rounded source. HHV is not used. Do **not** add the H2 LHV to total electricity: it is an energy carrier produced using the electrolysis electricity already counted. No efficiency is inferred from this simplified accounting.

## Illustrative inputs

| Input | Default | Meaning and provenance |
|---|---:|---|
| Ore | 1000 kg/batch | Assumed batch size |
| Hematite mass fraction | 0.95 | Assumed; balance is inert gangue |
| Hematite conversion | 0.90 | Assumed fraction of hematite reacting |
| Hydrogen utilization | 0.70 | Assumed fraction of fed hydrogen reacted, not a recycle efficiency |
| Electrolysis electricity intensity | 50 kWh/kg H2 | Assumed electricity per kg of H2 supplied to reactor; not fitted to a plant |
| Delivered heat | 0.60 kWh/kg ore | Assumed aggregate external process heat demand, including any modeled reaction heat |
| Electric heater efficiency | 0.90 | Assumed delivered heat/electricity ratio |
| Hydrogen LHV | 33.33 kWh/kg H2 | Assumed reference value, consistent when rounded with the cited 33.3 kWh/kg; not used to compute electricity |

These are illustrative choices, not values extracted from the source. Fractions must be in [0, 1], except utilization and heater efficiency which must be in (0, 1]; masses and energy intensities must be finite and nonnegative. Inputs that overflow the finite numerical range are rejected. Zero conversion or zero feed is allowed. Electrolysis intensity is not checked for thermodynamic feasibility; users must select physically appropriate values. No scaling to an annual operation is implied.

## Where the question comes from

Thank you to **Cole Hardy Burton** and advisor Robert F. Speyer for the openly described research topic: [*Process Characterization of Hydrogen Direct Reduction of Stainless Steel Oxides*](https://hdl.handle.net/1853/80296), Georgia Institute of Technology, December 2025. That work concerns stainless-steel oxide mixtures and experimental characterization; this independent hematite-only model does not reproduce its experimental materials, data, figures, code, or findings. Its topic motivated this educational exercise, not endorsement or collaboration.

Project attribution: [Rajat Kumar, ORCID 0009-0009-8115-8099](https://orcid.org/0009-0009-8115-8099). See [REFERENCE_AUDIT.md](REFERENCE_AUDIT.md) for source and licensing boundaries.

### Software acknowledgments

<details>
<summary>Show the software and versions</summary>

Thank you to the maintainers and developers of the tools used for this project:

| Software | Actual use | Verified version or identification |
|---|---|---|
| [Python](https://www.python.org/) and its standard library | Implemented and ran the analytical model, examples, tests, and MATLAB cross-check reference | Python 3.14.6 from the local Anaconda installation |
| [MATLAB](https://www.mathworks.com/products/matlab.html) | Implemented and ran an independent analytical calculation and cross-check | Launched from the local MATLAB R2026b installation; full build number not queried |
| [GitHub Copilot](https://github.com/features/copilot) | Assisted with code, documentation, and verification in this project session | App version not verified |
| [curl](https://curl.se/) and [pypdf](https://pypdf.readthedocs.io/) | Retrieved and inspected the cited heating-value presentation | curl 8.21.0; pypdf 7.3.1 |

Python and MATLAB are implementation languages; the balance is calculated analytically, so **no numerical solver** was used. The attribution to Rajat Kumar identifies the confirmed copyright holder for original code; it does not imply the source author or software maintainers contributed to this project. The project does not redistribute these tools, and their respective licenses apply independently of this project's MIT license.

</details>

## Limits

- Pure hematite with inert gangue; no carbon, alloys or partly reduced oxides.
- The process heat is one assumed number, not a calculated heat balance.
- No hydrogen recycling, melting, compression or heat recovery.

## The other small models in this series

- [Why does a hydrogen vessel get hot when it is filled?](https://github.com/errajat060/compressed-hydrogen-bunkering)
- [Can an offshore wind plant make hydrogen and its own water?](https://github.com/errajat060/offshore-wind-hydrogen-water)
- [How big must a solar and hydrogen island grid be?](https://github.com/errajat060/solar-hydrogen-microgrid-sizing)
- [Can the waste heat of an electrolyzer warm homes?](https://github.com/errajat060/electrolyzer-waste-heat-district-energy)

<!-- related -->
## Related projects

- [How much hydrogen fits through an old gas pipe?](https://github.com/errajat060/hydrogen-pipeline-repurposing)
- [Hydrogen by pipeline or made on site?](https://github.com/errajat060/hydrogen-pipeline-vs-onsite-germany)
- [How much power does an alkaline plant need at part load?](https://github.com/errajat060/alkaline-electrolysis-plant-balance)
- [All my projects](https://github.com/errajat060/energy-modelling-projects)
<!-- /related -->

## Questions and thanks

- **A question or a mistake?** [Open an issue](https://github.com/errajat060/hydrogen-dri-steel-balance/issues/new) or [write to me from my website](https://errajat060.github.io/energy-modelling-projects/#write).
- **Was it useful?** A star helps other people find it. If you use a number, a figure or code, please cite it: GitHub shows "Cite this repository" on the right.

## Licence

Original project code is available under the [MIT License](LICENSE), copyright 2026 Rajat Kumar. The source and other third-party materials remain subject to their own rights.
