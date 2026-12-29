\# Turbofan Engine RUL Prediction



Remaining Useful Life (RUL) estimation for turbofan engines from multivariate sensor time series, served through a REST API and a dashboard.



\## Problem

Scheduled engine maintenance trades wasted component life against the risk of in-service failure. This project estimates RUL, the number of flight cycles before failure.



\## Data

NASA C-MAPSS simulated run-to-failure data. Each cycle records 3 operating settings and 21 sensor channels.



| Subset | Train / test engines | Operating conditions |

|---|---|---|

| FD001 | 100 / 100 | 1 |

| FD002 | 260 / 259 | 6 |



Training trajectories run until failure. Test trajectories stop earlier, and the target is the RUL at the last observed cycle.



\## Method

\- 14 sensors, plus a 5-cycle rolling mean of each (SQL window functions for FD001, pandas for FD002)

\- FD001: min-max scaling fitted on training data

\- FD002: z-score normalisation within each operating condition, using training statistics

\- RUL target capped at 125 cycles; 30-cycle input windows

\- Train/validation split by engine to avoid leakage

\- Models: XGBoost, LSTM and 1D-CNN. The FD002 LSTM adds higher dropout, weight decay, learning-rate scheduling and early stopping



\## Results

Test RMSE in cycles (lower is better). LSTM and CNN scores are means over 5 seeds.



| Model | FD001 | FD002 |

|---|---|---|

| XGBoost | 14.6 | \*\*13.8\*\* |

| LSTM | 14.6 | 14.8 |

| 1D-CNN | 14.5 | not tested |



FD001 is scored against true RUL. FD002 is scored against RUL capped at 125; against true RUL, XGBoost scores 26.6 and the LSTM 27.3.



\- The three models perform about the same on FD001. XGBoost is best on FD002.

\- Rolling means improved LSTM validation RMSE from 13.6 to 13.0 on FD001, with no clear test gain.

\- FD001 LSTM error averages 3.9 cycles for engines with 50 or fewer cycles left. Between 51 and 100 cycles it tends to overestimate.



!\[Predicted vs true RUL](results/lstm\_fd001\_errors.png)



\## Maintenance cost simulation

Assumed costs: failure 10, planned replacement 1, each unused cycle 0.01. Replacing at a predicted RUL of 15 cost 29% less than the best fixed-interval schedule.



This uses 20 FD001 validation engines, which also guided model selection, so treat the figure as optimistic.



!\[Cost curve](results/cost\_curve\_fd001.png)



\## Dashboard

!\[Dashboard](images/dashboard.png)



\## Running it



API with Docker:



```bash

docker build -t turbofan-api .

docker run --rm -p 8000:8000 turbofan-api

```



Interactive docs are at http://127.0.0.1:8000/docs.



The dashboard and example client need the C-MAPSS text files in `data/raw/`:



```bash

pip install -r requirements.txt

python -m streamlit run dashboard.py

python try\_api.py   # with the API running

```



The API and dashboard serve the FD001 LSTM.



\## Repository layout

\- `notebooks/`: exploration, training and analysis

\- `src/`: data loading, features, model, prediction and API

\- `models/`: trained weights and scaling statistics

\- `results/`: metrics and plots

