import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.stattools import adfuller
from sklearn.metrics import mean_absolute_error, mean_squared_error

# Load the dataset 
df = pd.read_csv(r"C:\Users\prach\Downloads\archive\sales_data_sample.csv", encoding = "latin1")
print(df.head())

# Date conversion and indexing 
df['ORDERDATE'] = pd.to_datetime(df['ORDERDATE'])
df.set_index("ORDERDATE", inplace=True)

print("\nDate Range")
print("Start:", df.index.min())
print("End:",df.index.max())

# Monthly Sales Aggregation 
monthly_sales = df['SALES'].resample('ME').sum()
print(monthly_sales.head())

# Visualization 
plt.figure(figsize=(10, 6))
plt.plot(monthly_sales, label="Monthly Sales")
plt.title("Monthly Sales trend")
plt.xlabel("Date")
plt.ylabel("Sales")
plt.legend()
plt.show()

# Stationarity Check (ADF test) 
adf_result = adfuller(monthly_sales)
print("\nADF Statistic : ", adf_result[0])
print("\np-value : ", adf_result[1])

# Log transformation 
monthly_sales_log = np.log(monthly_sales)

# Train test split 
train = monthly_sales_log[:-6]
test = monthly_sales_log[-6:]

# SARIMA model training 
model = SARIMAX(
        train,
        order=(1, 1, 1),
        seasonal_order=(1, 1, 1, 12),
        enforce_stationarity=False,
        enforce_invertibility=False
)

model_fit = model.fit()

print(model_fit.summary())

# Forecast on test data 
forecast_test = model_fit.get_forecast(steps=len(test))
forecast_mean_log = forecast_test.predicted_mean

# Convert back to sales scale 
forecast_mean = np.exp(forecast_mean_log)
test_actual = np.exp(test)

# Model Evaluation 
mae = mean_absolute_error(test_actual, forecast_mean)
rmse = np.sqrt(mean_squared_error (test_actual, forecast_mean))

print("\nMAE : ", mae)
print("\nRMSE : ", rmse)

# Create comparison dataframe for test period 
results_df = pd.DataFrame({
    "Order Date" : test_actual.index,
    "Actual Sales" : test_actual.values,
    "Forecasted Sales" : forecast_mean.values
})

results_df.set_index("Order Date", inplace = True)

print("\nTest period Forecast vs Actual")
print(results_df)

# Plot Forecast vs Actual 
plt.figure(figsize=(10, 6))

plt.plot(np.exp(train), label = "Training Sales")
plt.plot(test_actual, label = "Actual Test Sales")
plt.plot(forecast_mean, label = "Forecasted Sales", linestyle = "--")

plt.title("Forecasted vs Actual Monthly Sales")
plt.xlabel("Date")
plt.ylabel("Sales")
plt.legend()
plt.show()

# Forecast Next 12 months 
future_forecast = model_fit.get_forecast(steps=12)
future_mean_log = future_forecast.predicted_mean
future_mean = np.exp(future_mean_log)

future_ci = future_forecast.conf_int()
future_ci_exp = np.exp(future_ci)

# Create future forecast Dataframe 
future_df = pd.DataFrame({
    "Order Date" : future_mean.index,
    "Forecasted Sales" : future_mean.values,
    "Lower CI" : future_ci_exp.iloc[:,0].values,
    "Upper CI" : future_ci_exp.iloc[:,1].values
})

future_df.set_index("Order Date", inplace = True)

print("\nNext 12 months forecast : ")
print(future_df)

# Future Forecast Plot 
plt.figure(figsize=(10, 6))

plt.plot(monthly_sales, label = "Historical Sales")
plt.plot(future_mean, label = "Forecastes next 12 months sales", linestyle = "--")

plt.title("Next 12 months sales forecast")
plt.xlabel("Date")
plt.ylabel("Sales")
plt.legend()
plt.show()