import yfinance as yf
import matplotlib.pyplot as plt
import mplcursors

plt.style.use("classic")

#source: https://wire.insiderfinance.io/calculate-rsi-with-python-and-yahoo-finance-c8fb78b1c199
def RSI(info, window=14, adjust=False):
    delta = info["Close"].diff(1).dropna()
    loss = delta.copy()
    gains = delta.copy()

    gains[gains < 0] = 0
    loss[loss > 0] = 0

    gain_ewm = gains.ewm(com=window - 1, adjust=adjust).mean()
    loss_ewm = abs(loss.ewm(com=window - 1, adjust=adjust).mean())

    RS = gain_ewm / loss_ewm
    RSI = 100 - 100 / (1 + RS)

    return RSI

stock = yf.Ticker("NVDA") #choose stock
daySelect = 365 # select number of days that is displayed
starting_capital = 1000 #choose starting cash

info = stock.history(period="max")

info["RSI"] = RSI(info)
info["MA50"] = info["Close"].rolling(50).mean()
info["MA200"] = info["Close"].rolling(200).mean()

info["Buy"] = (info["RSI"] < 30) & (info["RSI"].shift(1) >= 30)
info["Sell"] = (info["RSI"] > 70) & (info["RSI"].shift(1) <= 70)

display = info.tail(daySelect)

buy_signal = display[display["Buy"]]
sell_signal = display[display["Sell"]]

initial_price = display["Close"].iloc[0]
shares_bh = starting_capital / initial_price
buy_and_hold_value = display["Close"] * shares_bh

capital = starting_capital
shares = 0
portfolio_value = []

for i in range(len(display)):
    row = display.iloc[i]
    close_price = round(row["Close"], 2)
    
    if row["Buy"] and capital > 0:
        shares = round((capital / close_price), 4) 
        capital = 0
        print(row.name.date(), "BUY:", shares, "shares at $", close_price, "Cash left: $",capital)
        
    elif row["Sell"] and shares > 0:
        capital = round((capital + (shares * close_price)), 2)
        print(row.name.date(), "SELL:", shares, "shares at $", close_price, "Cash: $",capital)
        shares = 0
    
    total_value = capital + shares * close_price
    portfolio_value.append(total_value)

display["Portfolio Value"] = portfolio_value
final_value = portfolio_value[-1]

profit = final_value - starting_capital
profit_percent = (profit / starting_capital) * 100

print("Start Portfolio Value:", starting_capital)
print("Final Portfolio Value:", round(final_value, 2))
print("Profit: $", round(profit, 2))
print("Profit Percentage:", round(profit_percent, 2), "%")

fig, (ax1, ax2, ax3) = plt.subplots(3, 1, sharex=True)


ax1.plot(display["Close"], "blue", label="Close")
ax1.plot(display["MA50"], "green", label="MA50")
ax1.plot(display["MA200"], "red", label="MA200")
ax1.set_title("Price Chart")
ax1.legend(loc="upper left", fontsize=10, framealpha = 0.3)

ax2.plot(display["RSI"], "blue", label="RSI")
ax2.axhspan(0, 30, facecolor = "green", alpha = 0.3)
ax2.axhspan(70, 100, facecolor = "red", alpha = 0.3)
ax2.set_title("RSI Chart")
ax2.set_ylim(0, 100)

ax3.plot(display["Portfolio Value"], label="RSI Strategy")
ax3.plot(buy_and_hold_value, label="Buy and Hold")
ax3.set_title("Portfolio Value Comparison")
ax3.legend(loc="upper left", fontsize=10, framealpha = 0.3)

plt.xticks(rotation=45)
plt.tight_layout()

#mplcursors.cursor(hover = True)

plt.show()

