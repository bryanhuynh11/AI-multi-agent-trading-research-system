import os # for saving the data to a csv file
import pandas as pd # for data manipulation
import yfinance as yf # downloading data from yfinance

ticker = "MNQ=F"
csv_path = "data/mnq_5m.csv"

# checking if file already exists
if os.path.exists(csv_path):
    print("Found saved data - loading from file...")
    df = pd.read_csv(csv_path, index_col=0, parse_dates=True) # loads the data from csv file
else:
    print("No saved data found - downloading from yfinance...")
    df = yf.download(ticker, period="60d", interval="5m") # download data from yfinance
    os.makedirs("data", exist_ok=True) # creates data directory if it doesn't exist
    df.to_csv(csv_path) # saves the data to csv file
    print(f"Data has been saved to {csv_path}") # confirms the data to console

print(f"\nTotal bars: {len(df)}") # prints total number bars to console
print(f"Date range: {df.index[0]} to {df.index[-1]}") # prints date range to console
print("\nLast 5 bars:") # prints the last 5 bars to console
print(df.tail(5)) # prints the last 5 bars to console

