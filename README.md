# Highway Material Test Analysis Dashboard

An educational Streamlit dashboard for entering common highway-material laboratory observations, reviewing transparent calculations, comparing results with verified project limits, and exporting a session history.

> This is a college engineering/project tool. It is not a professional certification, laboratory accreditation, or pavement-design system.

## Problem statement

Material test observations are often recorded manually, making arithmetic, traceability, and result comparison difficult. This application gives a civil engineering student or site engineer a small, explainable workflow: enter observations, calculate derived values, inspect a chart, and record the result.

## Objectives and features

- Six working modules: sieve analysis, aggregate impact value, CBR, bitumen penetration, bitumen ductility, and bitumen softening point.
- User-friendly validation for empty, negative, non-numeric, inconsistent, and physically impossible inputs.
- Intermediate calculations shown in tables or explanatory text.
- Simple Plotly charts for particle-size distribution and CBR load–penetration data.
- Session-only test history with filtering.
- Pandas CSV export containing metadata, observations, calculations, specification, status, and remarks.
- A single editable specification file at `config/specifications.py`.

## Technology

Python, Streamlit, Pandas, NumPy, Plotly, and pytest. No database, machine learning, AI prediction, or external service is used.

## Specification and standards policy

No acceptance limits are invented in this repository. Each test currently reports `NOT CONFIGURED` until the project owner verifies the material grade, test conditions, applicable contract, and standard edition. Add verified `min`, `max`, and `standard` values in `config/specifications.py`; the UI will then calculate PASS/FAIL for the relevant scalar result.

The formulas implemented are generic arithmetic expressions, not a claim that one jurisdictional standard has been fully implemented:

- Sieve: `% retained = retained mass / total mass × 100`; cumulative retained is summed; `% passing = 100 − cumulative retained`.
- Aggregate impact: `AIV = mass passing specified sieve / original dry mass × 100`.
- CBR: load is linearly interpolated at 2.5 and 5.0 mm when observed; `CBR = measured load / user-supplied verified reference load × 100`.
- Bitumen penetration and ductility: mean and max–min range of trial readings.
- Softening point: mean and max–min difference of trial temperatures.

For production use, confirm apparatus, specimen preparation, loading rate, conditioning, correction rules, units, reference loads, and acceptance limits against the standard named by the project engineer. This project deliberately does not claim a standard that has not been verified.

## Data flow

Sidebar metadata → selected module inputs → validation → calculation function → intermediate table/plot → specification status → session history → CSV export.

## Project structure

```text
highway-material-test-dashboard/
├── app.py
├── requirements.txt
├── README.md
├── config/specifications.py
├── calculations/
├── utils/
├── sample_data/sample_test_results.csv
└── tests/test_calculations.py
```

## Installation and running

From the project directory:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Run unit tests with:

```bash
pytest -q
```

## Example workflow

1. Enter project, date, source, and location in the sidebar.
2. Select Sieve Analysis and enter matching sieve-size and retained-mass lists.
3. Review the calculation table, mass check, and particle-size curve.
4. Review the displayed source/standard and configured-limit state.
5. Save the result, repeat for other tests, inspect Test History, and export CSV.

## Limitations

- History exists only for the current Streamlit session; CSV is the persistence mechanism.
- Limits are not pre-populated and must be verified for each project.
- CBR correction rules and reference loads are user-supplied rather than assumed.
- The app is not a laboratory information management system and does not provide audit signatures, authentication, calibration records, or design recommendations.

## Future improvements

Verified specification profiles by material/layer, controlled project templates, authenticated audit trails, richer CBR correction workflows, report PDF generation, and laboratory instrument import could be added after requirements and standards are formally selected.

## Interview explanation (about two minutes)

“I built a Streamlit dashboard to make highway material test calculations more consistent and explainable. The user enters project metadata and observations for six common tests. Each test has its own small Python calculation module, so the formulas are easy to inspect and unit test. The dashboard shows intermediate values—for example cumulative retained and percentage passing in sieve analysis, or interpolated loads in CBR—then plots the engineering relationship where useful. I kept specification limits in one configuration module instead of scattering them through the code. Because limits depend on material grade, layer, test condition, and standard edition, unverified values remain Not Configured rather than being guessed. Completed results are stored in the Streamlit session and flattened with Pandas for CSV export. The main engineering limitation is that this is an educational calculation and traceability tool, not a replacement for a verified laboratory method or design review.”

## Likely interview questions and concise answers

1. **Why are limits configurable?** Acceptance criteria vary by material, layer, contract, and standard edition; hard-coding an unverified value could mislead the user.
2. **How is sieve analysis checked?** The app rejects negative values, checks total retained mass does not exceed sample mass, and calculates retained, cumulative retained, and passing percentages.
3. **How do you avoid a misleading CBR result?** The app only interpolates measured loads and requires the user to provide verified reference loads before converting them to CBR percentages.
4. **Why use separate calculation modules?** Separation keeps the UI readable, makes formulas independently testable, and makes future method changes localized.
5. **What would you add for production use?** Verified standard profiles, method-specific corrections and units, calibration/audit records, access control, and independent laboratory validation.
