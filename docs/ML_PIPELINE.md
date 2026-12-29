# ML Pipeline

The pipeline loads the cleaned Superstore data, validates it, and resamples
`Order Date` and `Sales` into monthly observations. Feature engineering adds
time-index and seasonal inputs. The data is split chronologically: 36
observations train and 12 test the candidates. The selected pipeline is
retried on all 48 observations and serialized to `artifacts/forecast_model.joblib`.

Inference reads the saved artifact and metadata. It generates future month
boundaries, applies the same feature logic, predicts, prevents negative
values, and returns a rounded monthly forecast. No retraining occurs during
API requests.

The 48-month dataset is small for a production forecasting system. The saved
holdout metrics describe model selection rather than a long-term rolling
deployment validation.
