# Predictive Analytics for Power Transformer Health Monitoring and Fault Diagnosis

## Run it (Python 3.10+)
    pip install -r requirements.txt
    python src/download_data.py
    python src/train_fault.py
    python src/train_health.py
    python src/predict.py data/sample_input.csv
    python src/trend.py data/sample_history.csv
    streamlit run app.py
    python -m pytest tests

## Structure
    app.py                  dashboard (single sample, batch CSV, trend)
    src/download_data.py    fetches both datasets
    src/dga_rules.py        limits, Duval Triangle 1, IEC 60599 ratios, CO2/CO flag
    src/features.py         feature engineering for the fault model
    src/train_fault.py      fault-type classification
    src/train_health.py     health-index regression
    src/predict.py          combined diagnosis
    src/trend.py            gas generation rate and days until a limit
    data/                   sample inputs (datasets are downloaded here)
    models/                 created by training
    tests/                  rule tests

## Method
1. Input: oil test results for one transformer.
2. Screening: any gas above its limit gives INVESTIGATE.
3. Fault type (only if INVESTIGATE): Duval Triangle, IEC 60599 ratios and an ML model.
4. Health index: regression on 14 oil parameters.
5. Trend: linear fit of each gas over time, projected to its limit.

## Datasets
| File | Rows | Content | Source |
|---|---|---|---|
| health_index.csv | 470 | 14 oil parameters, health index | github.com/easonlai/Power_Transformers_Failure_Prediction |
| dga_faults.csv | 117 | 5 gases, fault type confirmed by inspection | IEC TC 10 (Duval & dePablo, 2001, IEEE Electr. Insul. Mag. 17(2)), transcription at github.com/asaresilas/Intelligent-Power-Transformer-Fault-Diagnosis-Using-Dissolved-Gas-Analysis-and-Machine-Learning |

Redistribution rights for these files are unclear, so the data is downloaded, not bundled.
Confirm the terms before publishing. Cite Duval & dePablo for the fault data.

## Parameters
| Parameter | What it tells you |
|---|---|
| H2 (ppm) | Partial discharge; rises in most faults |
| CH4, C2H6 | Low to medium temperature overheating |
| C2H4 | High temperature overheating |
| C2H2 | Arcing / high-energy discharge |
| CO, CO2 | Ageing or overheating of paper insulation |
| O2, N2 | Sealing and oxidation condition |
| Water content | Moisture; lowers insulation strength and speeds paper ageing |
| Dielectric rigidity (kV) | Breakdown strength of oil; higher is better |
| Interfacial tension | Falls as oil ages; higher is better |
| Power factor / tan delta | Insulation losses; lower is better |
| DBDS | Corrosive sulphur compound that can damage copper windings |

Fault codes: PD partial discharge; D1 / D2 low / high energy discharge;
T1 / T2 / T3 thermal below 300 C / 300-700 C / above 700 C; T12 = T1 or T2; DT mixed.

## Results on these datasets
Fault type (117 records, macro-F1, 5-fold x 10): Duval Triangle 0.859, SVM 0.826,
Random Forest 0.800, Extra Trees 0.800.
Health index (470 records, 5-fold): Extra Trees MAE 5.84, R2 0.729; mean baseline MAE 15.88.

## Limitations (include these in your report)
- ML did not beat the Duval Triangle. The IEC TC 10 cases are closely tied to how these rules were
  developed, so the comparison may favour the rule. PD has only 9 examples.
- The fault data has no healthy samples, so normal/abnormal screening uses limits, not ML.
- Health index direction: in this data, HIGHER values go with more gas and shorter life expectation,
  so higher appears to mean WORSE. The source does not define it clearly. Verify before using it.
- The health index source and its formula are not documented.
- Neither dataset is a time series, so the trend module is shown on made-up data.
  A linear fit is a rough projection, not a failure-time prediction.
- Limits are IEEE C57.104-2008 Condition 1. The 2019 edition uses different tables.
- For study use. It is not a substitute for an engineer's assessment.

## Possible extensions
Add Rogers ratios and Duval Pentagon; SHAP explanations; IoT load and oil/winding temperature data;
real multi-year history per transformer.
