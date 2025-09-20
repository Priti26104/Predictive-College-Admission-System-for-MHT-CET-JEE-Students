import pandas as pd
import pytz
import logging as logger
from datetime import timedelta,datetime,timezone,time
import pandas_ta as pd_ta
import yfinance as yf




class PunitCombinedIndicatorsStrategy():
    def __init__(self,schwab,account_hash,settings,data,user_profile,**kwargs) -> None:
        # print("kwargs",kwargs)
        print("inside punit strategy class")
        print("%%%%%%%%% settinggs %%%%%%%%%%",settings)
        symbol_ticker = kwargs.get("symbol",None)


        #Get OHLC data and convert to df

        # ohlc_data = self.get_ohlc_data(schwab,settings)

        ohlc_data = self.get_ohlc_data_yf(schwab,settings)


        columns = ["datetime", "open", "high", "low", "close", "volume"]
        try:
            df = pd.DataFrame(ohlc_data['candles'], columns=columns)
            df = df.reset_index(drop=True)
            # # Convert 'datetime' (milliseconds) to readable date-time format
            # df['datetime'] = pd.to_datetime(df['datetime'], unit='ms')

            # Convert 'datetime' (milliseconds) to UTC timezone first
            df['datetime'] = pd.to_datetime(df['datetime'], unit='ms', utc=True)

            # Convert UTC to New York Time (Eastern Time)
            new_york_tz = pytz.timezone('America/New_York')
            df['datetime'] = df['datetime'].dt.tz_convert(new_york_tz)

            # Set datetime as the index (optional, but useful for time-series analysis)
            df.set_index('datetime', inplace=True)

        except BaseException as e:
            logger.info(e)
            print("error while fetching candle",e)

        try:
            # generate the new signals
            buy_signals,sell_signals = self.generate_buy_sell_signals(df,settings)
            print("buy_signals ******",buy_signals)
            print("sell_signals ******",sell_signals)
            utc_now = datetime.utcnow().replace(tzinfo=pytz.utc)
            new_york_tz = pytz.timezone('America/New_York')
            current_time_signal = utc_now.astimezone(new_york_tz)
            minutes = int(data["resolution"]) + 1
            print("signels checking from before of minutes=====",minutes)
            one_minute_before_current_time_signal = current_time_signal - timedelta(minutes= minutes)
            
            # self.place_stock_order(schwab,account_hash,settings,user_profile)
            # self.place_option_order(schwab,account_hash,settings,user_profile,"BUY")
            

            if buy_signals:
                for signal in buy_signals:
                    # Ensure signal is a timezone-aware datetime object
                    if isinstance(signal, str):
                        # If signal is a string, convert it to a datetime object
                        try:
                            # Assuming the signal string is in ISO format with timezone info (e.g., '2024-12-09T09:30:00+05:30')
                            signal = timezone.datetime.strptime(signal, "%Y-%m-%dT%H:%M:%S%z")
                        except ValueError:
                            # Handle the case where the signal string is not in the expected format
                            print(f"Invalid signal format: {signal}")
                            continue

                    # Check if signal is a valid datetime object (ensure it's timezone-aware)
                    if not isinstance(signal, datetime):
                        print(f"Skipping invalid signal: {signal}")
                        continue
                    print("Checking signal time range:", one_minute_before_current_time_signal, "<=", signal, "<=", current_time_signal)
                    # logger.info("one_minute_before_current_time_signal <= signal <= current_time_signal======="+str(one_minute_before_current_time_signal)+"****"+str(signal)+"****"+str(current_time_signal))
                    # Check if the signal is naive and make it aware if necessary
                    if signal.tzinfo is None:
                        # Attach the default timezone (use timezone.get_current_timezone() if you want to use the current default)
                        signal = timezone.make_aware(signal, timezone.get_current_timezone())

                    # Convert to local time (ONLY if necessary)
                    if signal.tzinfo != timezone.get_current_timezone():
                        signal = timezone.localtime(signal)
                    if one_minute_before_current_time_signal <= signal <= current_time_signal:
                        # Get the latest order placed within the last 5 minutes for the same symbol and user ID
                        five_minutes_ago = datetime.now(new_york_tz) - timedelta(minutes=5)
                        latest_order = OptionOrder.objects.filter(
                            user_id=user_profile.id_id,
                            symbol=settings["stock_name"],
                            time__gte=five_minutes_ago  # Only consider orders from the last 5 minutes
                        ).order_by('-time').first()
                        if latest_order:
                            print(f"Skipping duplicate order for symbol {settings['stock_name']} within the last 5 minutes.")
                            logger.info(f"Skipping duplicate order for symbol {settings['stock_name']} within the last 5 minutes.")
                            continue
                        else:
                            if settings['type'] == 'EQUITY':
                                    logger.info("********** INSIDE STOCK BUY ********" ) 
                                    self.place_stock_order(schwab,account_hash,settings,user_profile)
                            else:
                                logger.info("********** INSIDE OPTION BUY ********" ) 
                                self.place_option_order(schwab,account_hash,settings,user_profile,"BUY")
                
                    else:
                        print("skiping previous buy signals",signal)
            
            if sell_signals:
                for signal in sell_signals:
                    # Ensure signal is a timezone-aware datetime object
                    if isinstance(signal, str):
                        # If signal is a string, convert it to a datetime object
                        try:
                            # Assuming the signal string is in ISO format with timezone info (e.g., '2024-12-09T09:30:00+05:30')
                            signal = timezone.datetime.strptime(signal, "%Y-%m-%dT%H:%M:%S%z")
                        except ValueError:
                            # Handle the case where the signal string is not in the expected format
                            print(f"Invalid signal format: {signal}")
                            continue

                    # Check if signal is a valid datetime object (ensure it's timezone-aware)
                    if not isinstance(signal, datetime):
                        print(f"Skipping invalid signal: {signal}")
                        continue
                    # Debug print
                    print("Checking signal time range:", one_minute_before_current_time_signal, "<=", signal, "<=", current_time_signal)
                    # print("one_minute_before_current_time_signal <= signal <= current_time_signal=======",one_minute_before_current_time_signal,signal,current_time_signal)
                    # Check if the signal is naive and make it aware if necessary
                    if signal.tzinfo is None:
                        # Attach the default timezone (use timezone.get_current_timezone() if you want to use the current default)
                        signal = timezone.make_aware(signal, timezone.get_current_timezone())

                    # Convert to local time (ONLY if necessary)
                    if signal.tzinfo != timezone.get_current_timezone():
                        signal = timezone.localtime(signal)
                    if one_minute_before_current_time_signal <= signal <= current_time_signal:
                        five_minutes_ago = datetime.now(new_york_tz) - timedelta(minutes=5)
                        latest_order = OptionOrder.objects.filter(
                            user_id=user_profile.id_id,
                            symbol=settings["stock_name"],
                            time__gte=five_minutes_ago  # Only consider orders from the last 5 minutes
                        ).order_by('-time').first()
                        if latest_order:
                            print(f"Skipping duplicate order for symbol {settings['stock_name']} within the last 5 minutes.")
                            logger.info(f"Skipping duplicate order for symbol {settings['stock_name']} within the last 5 minutes.")
                            continue
                        else:
                            logger.info("********** INSIDE OPTION BUY PE********" ) 
                            self.place_option_order(schwab,account_hash,settings,user_profile,"SELL")
                
                    else:
                        print("skiping previous sell signals",signal)
            
        except BaseException as e:
            logger.info(e)

    def _time_convert(self, dt = None, form="8601"):
        if dt is None or not isinstance(dt, datetime):
            return dt
        elif form == "8601":  # assume datetime object from here on
            return f"{dt.isoformat().split('+')[0][:-3]}Z"
        elif form == "epoch":
            return int(dt.timestamp())
        elif form == "epoch_ms":
            return int(dt.timestamp() * 1000)
        elif form == "YYYY-MM-DD":
            return dt.strftime("%Y-%m-%d")
        else:
            return dt

    def get_ohlc_data(self,schwab,settings):
        print("\nGet price history for a symbol")
        response = {}
        # Get current time in epoch format
        current_time = int(time.time())
        # Get the time 1 week ago
        one_week_ago = datetime.now() - timedelta(weeks=1)
        # Convert one week ago to epoch format
        one_week_ago_epoch = int(one_week_ago.timestamp())
        print("startDate=one_week_ago_epoch, endDate=current_time",one_week_ago_epoch, current_time)

        hist_data = schwab.price_history(symbol=settings["stock_name"], 
            periodType="day", 
            period=3,
            frequency=int(settings["time_frame"]), 
            frequencyType="minute",
            # startDate= self._time_convert(one_week_ago_epoch, 'epoch_ms'),
            # endDate= self._time_convert(current_time, 'epoch_ms'),
            # startDate=one_week_ago_epoch, 
            # endDate=current_time, 
            needExtendedHoursData=True, 
            needPreviousClose=True).json()
        # print("hist data<<<<<<<<<<",hist_data)
        response["candles"] = hist_data["candles"]
        return response

    def get_ohlc_data_yf(self,schwab,settings):
        import yfinance as yf
        import pandas as pd
        from datetime import datetime, timedelta

        try:
            ticker = settings["stock_name"]
            if settings["bot_number"] == "BOT_ONE_STOCK":
                time.sleep(1)
            elif settings["bot_number"] == "BOT_TWO_STOCK":
                time.sleep(2)
            elif settings["bot_number"] == "BOT_THREE_STOCK":
                time.sleep(3)
            elif settings["bot_number"] == "BOT_ONE_OPTION":
                time.sleep(4)
            elif settings["bot_number"] == "BOT_TWO_OPTION":
                time.sleep(5)
            elif settings["bot_number"] == "BOT_THREE_OPTION":
                time.sleep(6)

            # Fetch historical minute-level data
            data = yf.download(ticker, period="7d", interval=str(settings["time_frame"])+"m")
            # If data is empty, return an empty dictionary
            if data.empty:
                return {"error": "No data retrieved for the given ticker and timeframe"}
            # Handle multi-index columns
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)
            data.reset_index(inplace=True)
            data.rename(columns={
                "Datetime": "datetime",
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume"
            }, inplace=True)
            data["datetime"] = data["datetime"].astype("int64") // 10**6  
            ohlc_data = {"candles": data.to_dict(orient="records")}
            return ohlc_data

        except Exception as e:
            return {"error": f"Failed to fetch data: {str(e)}"}


    def get_options_by_expiry(self,df, expiry):
        # Filter the DataFrame for the given expiration date
        filtered_df = df[df['expiration_date'] == expiry]
        
        # Create a dictionary with strike_price as key and symbol as value
        options_dict = dict(zip(filtered_df['strike_price'], filtered_df['symbol']))
        
        return options_dict

    def get_atm_strike(self,strike_dict, stock_price, strike_selected,optionType):
        # Convert strike prices to a sorted list of floats
        strike_prices = sorted(map(float, strike_dict.keys()))

        # Find the nearest ATM strike price
        nearest_strike = min(strike_prices, key=lambda x: abs(x - stock_price))

        # Get the index of the nearest strike price
        atm_index = strike_prices.index(nearest_strike)

        # Apply the strike_selected offset
        if optionType == "CE":
            target_index = atm_index + strike_selected
        else:
            target_index = atm_index - strike_selected

        # Ensure the index is within bounds
        if 0 <= target_index < len(strike_prices):
            return strike_prices[target_index]
        else:
            return None  # Return None if the offset is out of bounds


    # Place order
    def place_option_order(self, schwab, account_hash, settings, user_profile,signal):
        try:
            qtdata = schwab.quote(settings["stock_name"], fields=None)
            qtdata = qtdata.json()
            last_price_quote = qtdata[settings["stock_name"]]['quote']['lastPrice']
            print("current stock price****",last_price_quote)
            ot_data = schwab.option_chains(settings["stock_name"], contractType=None, strikeCount=10, includeUnderlyingQuote=None, strategy=None, interval=None, strike=None, range="ATM", fromDate=None, toDate=None, volatility=None, underlyingPrice=None, interestRate=None, daysToExpiration=None, expMonth=None, optionType=None, entitlement=None)
            ot_data = ot_data.json()
            calls_data = []
            puts_data = []
            # Parsing the call options
            for date, strikes in ot_data['callExpDateMap'].items():
                for strike, options in strikes.items():
                    for option in options:
                        calls_data.append({
                            'expiration_date': date.split(':')[0],
                            'strike_price': strike,
                            'option_type': option['putCall'],
                            'symbol': option['symbol'],
                            'bid': option['bid'],
                            'ask': option['ask'],
                            'last': option['last']
                        })

            # Parsing the put options
            for date, strikes in ot_data['putExpDateMap'].items():
                for strike, options in strikes.items():
                    for option in options:
                        puts_data.append({
                            'expiration_date': date.split(':')[0],
                            'strike_price': strike,
                            'option_type': option['putCall'],
                            'symbol': option['symbol'],
                            'bid': option['bid'],
                            'ask': option['ask'],
                            'last': option['last']
                        })

            # Create DataFrames for call and put options
            calls_df = pd.DataFrame(calls_data)
            puts_df = pd.DataFrame(puts_data)
            # Output the DataFrames
            expiry_date = settings['expiry_date']

            if signal == "BUY":
                print("Call Options DataFrame:")
                ce_options_dict = self.get_options_by_expiry(calls_df, expiry_date)
                print(ce_options_dict)
                #code for CE BUY
                ce_buy_option_strike = self.get_atm_strike(ce_options_dict, last_price_quote, int(settings['strike_price_ce_buy']),"CE")
                print("ce_buy_option_strike********",ce_buy_option_strike) 
                #code for CE SELL
                ce_sell_option_strike = self.get_atm_strike(ce_options_dict, last_price_quote, int(settings['strike_price_ce_sell']),"CE")
                print("ce_sell_option_strike********",ce_sell_option_strike) 
                ce_buy_option_symbol = ce_options_dict.get(str(ce_buy_option_strike), "Not Found")
                ce_sell_option_symbol = ce_options_dict.get(str(ce_sell_option_strike), "Not Found")
                # place an order, get the details
                order = {"orderType": "MARKET",
                        "session": "NORMAL",
                        "duration": "DAY",
                        "orderStrategyType": "SINGLE",
                        "orderLegCollection": [
                            {
                                "instruction": "SELL_TO_OPEN",
                                "quantity": int(settings['price_or_qty_value_ce_sell']),
                                "instrument": {
                                    "assetType": "OPTION",
                                    "symbol": ce_sell_option_symbol
                                }
                            },
                            {
                                "instruction": "BUY_TO_OPEN",
                                "quantity": int(settings['price_or_qty_value_ce_buy']),
                                "instrument": {
                                    "assetType": "OPTION",
                                    "symbol": ce_buy_option_symbol
                                }
                            }
                        ],
                        "complexOrderStrategyType": "CUSTOM"
                        }
                print("Order Params******",order)
                resp = schwab.order_place(account_hash, order)
                print(f"Response code: {resp}")
                # get the order ID - if order is immediately filled then the id might not be returned
                order_id = resp.headers.get('location', '/').split('/')[-1]
                print(f"Order id: {order_id}")
                # Get current time in UTC
                utc_now = timezone.now()
                new_york_tz = pytz.timezone("America/New_York")
                new_york_time = utc_now.astimezone(new_york_tz)
                #save in db CE BUY
                CEBuyOrder = OptionOrder(
                    user_id=user_profile.id_id,
                    qty=int(settings['price_or_qty_value_ce_buy']),
                    symbol=settings["stock_name"],
                    ordertype=order["orderType"],
                    side= 1,
                    # productType=order["producttype"],
                    stopLoss= 0,
                    takeProfit= 0,
                    full_symbol=ce_buy_option_symbol,
                    type_of_stock="OPTION",
                    action="BUY",
                    broker="charles schwab",
                    time_frame=int(settings["time_frame"]),
                    strategy=settings["strategy"],
                    active = True,
                    order_details=order_id,
                    api_response=resp,
                    order_id=order_id,
                    time = new_york_time
                )
                CEBuyOrder.save()
                #save in db CE SELL
                CESellOrder = OptionOrder(
                    user_id=user_profile.id_id,
                    qty=int(settings['price_or_qty_value_ce_sell']),
                    symbol=settings["stock_name"],
                    ordertype=order["orderType"],
                    side= 0,
                    # productType=order["producttype"],
                    stopLoss= 0,
                    takeProfit= 0,
                    full_symbol=ce_sell_option_symbol,
                    type_of_stock="OPTION",
                    action="SELL",
                    broker="charles schwab",
                    time_frame=int(settings["time_frame"]),
                    strategy=settings["strategy"],
                    active = True,
                    order_details=order_id,
                    api_response=resp,
                    order_id=order_id,
                    time = new_york_time
                )
                CESellOrder.save()

            else:
                print("Put Options DataFrame:")
                pe_options_dict = self.get_options_by_expiry(puts_df, expiry_date)
                print(pe_options_dict)
                #code for PE BUY
                pe_buy_option_strike = self.get_atm_strike(pe_options_dict, last_price_quote, int(settings['strike_price_pe_buy']),"PE")
                print("pe_buy_option_strike********",pe_buy_option_strike) 
                #code for PE SELL
                pe_sell_option_strike = self.get_atm_strike(pe_options_dict, last_price_quote, int(settings['strike_price_pe_sell']),"PE")
                print("pe_sell_option_strike********",pe_sell_option_strike) 
                pe_buy_option_symbol = pe_options_dict.get(str(pe_buy_option_strike), "Not Found")
                pe_sell_option_symbol = pe_options_dict.get(str(pe_sell_option_strike), "Not Found")
                # place an order, get the details
                order = {"orderType": "MARKET",
                        "session": "NORMAL",
                        "duration": "DAY",
                        "orderStrategyType": "SINGLE",
                        "orderLegCollection": [
                            {
                                "instruction": "SELL_TO_OPEN",
                                "quantity": int(settings['price_or_qty_value_pe_sell']),
                                "instrument": {
                                    "assetType": "OPTION",
                                    "symbol": pe_sell_option_symbol
                                }
                            },
                            {
                                "instruction": "BUY_TO_OPEN",
                                "quantity": int(settings['price_or_qty_value_pe_buy']),
                                "instrument": {
                                    "assetType": "OPTION",
                                    "symbol": pe_buy_option_symbol
                                }
                            }
                        ],
                        "complexOrderStrategyType": "CUSTOM"
                        }
                print("Order Params******",order)
                resp = schwab.order_place(account_hash, order)
                print("\nPlace an order for OPTION:")
                print(f"Response code: {resp}")
                # get the order ID - if order is immediately filled then the id might not be returned
                order_id = resp.headers.get('location', '/').split('/')[-1]
                print(f"Order id: {order_id}")
                # Get current time in UTC
                utc_now = timezone.now()
                new_york_tz = pytz.timezone("America/New_York")
                new_york_time = utc_now.astimezone(new_york_tz)
                #save in db PE BUY
                PEBuyOrder = OptionOrder(
                    user_id=user_profile.id_id,
                    qty=int(settings['price_or_qty_value_pe_buy']),
                    symbol=settings["stock_name"],
                    ordertype=order["orderType"],
                    side= 1,
                    # productType=order["producttype"],
                    stopLoss= 0,
                    takeProfit= 0,
                    full_symbol=pe_buy_option_symbol,
                    type_of_stock="OPTION",
                    action="BUY",
                    broker="charles schwab",
                    time_frame=int(settings["time_frame"]),
                    strategy=settings["strategy"],
                    active = True,
                    order_details=order_id,
                    api_response=resp,
                    order_id=order_id,
                    time = new_york_time
                )
                PEBuyOrder.save()
                #save in db PE SELL
                PESellOrder = OptionOrder(
                    user_id=user_profile.id_id,
                    qty=int(settings['price_or_qty_value_pe_sell']),
                    symbol=settings["stock_name"],
                    ordertype=order["orderType"],
                    side= 0,
                    # productType=order["producttype"],
                    stopLoss= 0,
                    takeProfit= 0,
                    full_symbol=pe_sell_option_symbol,
                    type_of_stock="OPTION",
                    action="SELL",
                    broker="charles schwab",
                    time_frame=int(settings["time_frame"]),
                    strategy=settings["strategy"],
                    active = True,
                    order_details=order_id,
                    api_response=resp,
                    order_id=order_id,
                    time = new_york_time
                )
                PESellOrder.save()
        except BaseException as e:
            logger.info("Error In Order Placement OPTION")
            logger.info(e)
            print("Error In Order Placement OPTION",e) 

    
    def place_stock_order(self, schwab, account_hash, settings, user_profile):
        try:
            print("**** place_stock_order *******")
            # place an order, get the details, then cancel it (uncomment to test)
            order = {"orderType": "MARKET",
                    "session": "NORMAL",
                    "duration": "DAY",
                    "orderStrategyType": "SINGLE",
                    "orderLegCollection": [
                        {"instruction": "BUY",
                        "quantity": int(settings['price_or_qty_value']),
                        "instrument": {"symbol": settings["stock_name"],
                                        "assetType": "EQUITY"
                                        }
                        }
                    ]
                    }
            resp = schwab.order_place(account_hash, order)
            print("\nPlace an order:")
            print(f"Response code: {resp}")
            # get the order ID - if order is immediately filled then the id might not be returned
            order_id = resp.headers.get('location', '/').split('/')[-1]
            print(f"Order id: {order_id}")
            # Get current time in UTC
            utc_now = timezone.now()
            new_york_tz = pytz.timezone("America/New_York")
            new_york_time = utc_now.astimezone(new_york_tz)
            order = OptionOrder(
                user_id=user_profile.id_id,
                qty=int(settings['price_or_qty_value']),
                symbol=settings["stock_name"],
                ordertype=order["orderType"],
                side= 1,
                # productType=order["producttype"],
                stopLoss= 0,
                takeProfit= 0,
                full_symbol=settings["stock_name"],
                type_of_stock=" EQUITY",
                action="BUY",
                broker="charles schwab",
                time_frame=int(settings["time_frame"]),
                strategy=settings["strategy"],
                active = True,
                order_details=order_id,
                api_response=resp,
                order_id=order_id,
                time = new_york_time
            )
            order.save()
        except BaseException as e:
            logger.info("Error In Order Placement STOCK")
            logger.info(e)
            print("Error In Order Placement STOCK",e) 


    # Calculate VWAP
    def calculate_vwap(self, ohlc_data):
        ohlc_data = ohlc_data.sort_values("datetime").copy()

        # Convert columns to float (if necessary)
        ohlc_data[['high', 'low', 'close', 'volume']] = ohlc_data[['high', 'low', 'close', 'volume']].astype(float)

        # Calculate VWAP and directly assign the result (since it returns a Series)
        ohlc_data["vwap"] = pd_ta.vwap(
            high=ohlc_data["high"], 
            low=ohlc_data["low"], 
            close=ohlc_data["close"], 
            volume=ohlc_data["volume"]
        )

        return ohlc_data

    # Calculate EMA (Exponential Moving Average)
    def calculate_ema(self, ohlc_data, period=9):
        ohlc_data[f'EMA_{period}'] = ohlc_data['close'].ewm(span=period, adjust=False).mean()
        return ohlc_data

    # Calculate Supertrend
    def calculate_supertrend(self, ohlc_data, period=14, multiplier=3):

        supertrend_values = pd_ta.supertrend(ohlc_data['high'], ohlc_data['low'], ohlc_data['close'], length=period, multiplier=multiplier)
        Coloumn_Name = 'SUPERT_'+str(period)+"_"+str(multiplier)+".0"
        print("Coloumn_Name",Coloumn_Name)
        supertrend_values = supertrend_values[Coloumn_Name]
        print("supertrend_values=",supertrend_values)
        return supertrend_values
    # Generate Buy/Sell Signals
    def generate_buy_sell_signals(self, ohlc_data, settings):
        # Step 1: Calculate indicators (VWAP, EMA, Supertrend)
        ohlc_data = self.calculate_vwap(ohlc_data)
        ohlc_data = self.calculate_ema(ohlc_data, int(settings["ema1"]))  # EMA 9
        ohlc_data = self.calculate_ema(ohlc_data, int(settings["ema2"]))  # EMA 21
        # ohlc_data = self.calculate_supertrend(ohlc_data, int(settings["supertrend_period"]),int(settings["supertrend_multiplier"]))
        ohlc_data['Supertrend'] = self.calculate_supertrend(ohlc_data, int(settings["supertrend_period"]),int(settings["supertrend_multiplier"]))

        ema_column_1 = "EMA_" + settings["ema1"]
        ema_column_2 = "EMA_" + settings["ema2"]


        # Remove the first 50 rows
        ohlc_data = ohlc_data.dropna()
        ohlc_data = ohlc_data.reset_index()

        #get the todays data only
        # Set the New York timezone
        ny_tz = pytz.timezone("America/New_York")
        
        # Get the current date in New York timezone
        today_date = datetime.now(ny_tz).date()

        # today_date = (datetime.now(ny_tz) - timedelta(days=1)).date()

        # Filter rows where the date matches today's date
        ohlc_data = ohlc_data[ohlc_data['datetime'].dt.tz_convert('America/New_York').dt.date == today_date]
    
        print("ohlc_data",ohlc_data)


        # Step 2: Generate Buy/Sell signals based on conditions
        buy_signals = []
        sell_signals = []
        last_signal = None 

        vwap_enable = settings["vwap_enable"]
        supertrend_enable = settings["supertrend_enable"]

        # Make sure the column 'datetime' exists, or replace it with the correct name
        if 'datetime' not in ohlc_data.columns:
            raise KeyError("'datetime' column not found in the DataFrame. Please check the column name.")

        for i in range(1, len(ohlc_data)):
            # Check EMA crossover
            # print("***** i ******",ohlc_data.iloc[i])
            ema_9_prev = ohlc_data[ema_column_1].iloc[i - 1]
            ema_21_prev = ohlc_data[ema_column_2].iloc[i - 1]
            ema_9_curr = ohlc_data[ema_column_1].iloc[i]
            ema_21_curr = ohlc_data[ema_column_2].iloc[i]

            # Buy signal (only if last signal was a sell or None)
            if last_signal != "buy" and (
                (vwap_enable == "INACTIVE" or ohlc_data['close'].iloc[i] > ohlc_data['vwap'].iloc[i]) and
                ema_9_prev < ema_21_prev and ema_9_curr > ema_21_curr and
                (supertrend_enable == "INACTIVE" or ohlc_data['Supertrend'].iloc[i] > ohlc_data['close'].iloc[i])
            ):
                print("***** buy signal ******", ohlc_data['datetime'].iloc[i])
                buy_signals.append(ohlc_data['datetime'].iloc[i])
                last_signal = "buy"  # Update last signal to buy

            # Sell signal (only if last signal was a buy)
            elif last_signal != "sell" and (
                (vwap_enable == "INACTIVE" or ohlc_data['close'].iloc[i] < ohlc_data['vwap'].iloc[i]) and
                ema_9_prev > ema_21_prev and ema_9_curr < ema_21_curr and
                (supertrend_enable == "INACTIVE" or ohlc_data['Supertrend'].iloc[i] < ohlc_data['close'].iloc[i])
            ):
                print("***** sell signal ******", ohlc_data['datetime'].iloc[i])
                sell_signals.append(ohlc_data['datetime'].iloc[i])
                last_signal = "sell"  # Update last signal to sell

        return buy_signals,sell_signals
