from datetime import datetime
import MetaTrader5 as mt5

# connect to mt5
if not mt5.initialize():
    print ("initialize failed")
    mt5.shutdown()
    exit()


# calculate ema
def calculate_ema(closes,period):
    k = 2/(period+1)

    #seed with SMA
    SMA_seed = sum(closes[:period])/period
    ema= [SMA_seed]
    for price in closes[period:]:
        new_ema = price * k + ema[-1] * (1-k)
        ema.append(new_ema)
    return ema

# calculate tema 
def calculate_tema (closes, period):
    # calculate each ema 
    ema_1 = calculate_ema(closes,period)
    ema_2 = calculate_ema(ema_1,period)
    ema_3 = calculate_ema(ema_2,period)

    tema = []
    for i in range(len(ema_3)):
        value = 3 * ema_1[i] - 3* ema_2[i] + ema_3[i]
        tema.append(value)
    return tema

# tema function
def create_tema(pair:str):
    # pull data from mt 5
    days_bars = mt5.copy_rates_from_pos(pair, mt5.TIMEFRAME_D1,0,800)
    h1_bars = mt5.copy_rates_from_pos(pair,mt5.TIMEFRAME_H1,0,300)
    if days_bars is None or h1_bars is None:
        print(f"Error: could not fetch data {pair}")
        print(f"MT5 Error: {mt5.last_error()}")
        return None
    # extract closes data to plain list
    d1_closes= [bar[4] for bar in days_bars]
    h1_closes = [bar [4] for bar in h1_bars]
    # calculate tema
    d1_tema = calculate_tema(d1_closes, 200)
    h1_tema = calculate_tema(h1_closes,50)

    # only trust the last value warm up discarded
    current_d1_tema = d1_tema[-1]
    current_h1_tema = h1_tema[-1]
    current_price = d1_closes[-1]
    
    # trend gate 
    if current_price > current_d1_tema:
        trend ="BULLISH"
    else:
        trend ="BEARISH"
    return current_d1_tema,current_h1_tema,current_price, trend

def main():
    while True:
        pair = input("Please input pair: \n").strip().upper()
        data= create_tema(pair)
        if data is None:
            continue
        print (f"\n{'='*40}")
        print (f"Pair           : {pair}")
        print (f"Current Price  : {data[2]}")
        print (f"D1 TEMA200     : {data[0]}")
        print (f"H1 TEMA 50     : {data[1]}")
        print (f"Trend          : {data[3]}")
        print (f"\n{'='*40}")
        another_input = input("need another pair?[y/n]\n")
        if another_input == "y":
            continue
        elif another_input == "n":
            mt5.shutdown()
            break
        else:
            print("wrong input — please enter y or n")

if __name__== "__main__":
    main()
