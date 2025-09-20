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
