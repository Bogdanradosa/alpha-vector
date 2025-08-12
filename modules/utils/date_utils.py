"""
Date utility functions
"""
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Optional, Tuple
import numpy as np

class DateUtils:
    """Utility functions for date handling in financial analysis"""
    
    @staticmethod
    def get_trading_days_between(start_date: datetime, end_date: datetime) -> int:
        """
        Calculate number of trading days between two dates
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            Number of trading days
        """
        # Create a date range and filter for weekdays
        date_range = pd.date_range(start=start_date, end=end_date, freq='D')
        trading_days = date_range[date_range.weekday < 5]  # Monday=0, Friday=4
        return len(trading_days)
    
    @staticmethod
    def get_quarter_end_dates(start_year: int, end_year: int) -> List[datetime]:
        """
        Get list of quarter end dates
        
        Args:
            start_year: Starting year
            end_year: Ending year
            
        Returns:
            List of quarter end dates
        """
        quarter_ends = []
        for year in range(start_year, end_year + 1):
            for month in [3, 6, 9, 12]:  # Q1, Q2, Q3, Q4 ends
                # Get last day of the month
                if month == 12:
                    next_month = datetime(year + 1, 1, 1)
                else:
                    next_month = datetime(year, month + 1, 1)
                quarter_end = next_month - timedelta(days=1)
                quarter_ends.append(quarter_end)
        
        return quarter_ends
    
    @staticmethod
    def get_month_end_dates(start_date: datetime, end_date: datetime) -> List[datetime]:
        """
        Get list of month end dates between two dates
        
        Args:
            start_date: Start date
            end_date: End date
            
        Returns:
            List of month end dates
        """
        month_ends = []
        current = start_date.replace(day=1)  # Start of month
        
        while current <= end_date:
            # Get last day of current month
            if current.month == 12:
                next_month = current.replace(year=current.year + 1, month=1)
            else:
                next_month = current.replace(month=current.month + 1)
            
            month_end = next_month - timedelta(days=1)
            
            if month_end <= end_date:
                month_ends.append(month_end)
            
            current = next_month
        
        return month_ends
    
    @staticmethod
    def get_rebalance_dates(start_date: datetime, 
                          end_date: datetime, 
                          frequency: str = 'quarterly') -> List[datetime]:
        """
        Get rebalancing dates based on frequency
        
        Args:
            start_date: Start date
            end_date: End date
            frequency: Rebalancing frequency ('monthly', 'quarterly', 'semi-annually', 'annually')
            
        Returns:
            List of rebalancing dates
        """
        if frequency == 'monthly':
            return DateUtils.get_month_end_dates(start_date, end_date)
        
        elif frequency == 'quarterly':
            start_year = start_date.year
            end_year = end_date.year
            quarter_ends = DateUtils.get_quarter_end_dates(start_year, end_year)
            return [date for date in quarter_ends if start_date <= date <= end_date]
        
        elif frequency == 'semi-annually':
            dates = []
            current_year = start_date.year
            while current_year <= end_date.year:
                # June 30 and December 31
                for month in [6, 12]:
                    if month == 6:
                        date = datetime(current_year, 6, 30)
                    else:
                        date = datetime(current_year, 12, 31)
                    
                    if start_date <= date <= end_date:
                        dates.append(date)
                
                current_year += 1
            return dates
        
        elif frequency == 'annually':
            dates = []
            current_year = start_date.year
            while current_year <= end_date.year:
                date = datetime(current_year, 12, 31)
                if start_date <= date <= end_date:
                    dates.append(date)
                current_year += 1
            return dates
        
        else:
            raise ValueError(f"Unsupported frequency: {frequency}")
    
    @staticmethod
    def get_lookback_date(current_date: datetime, 
                         periods: int, 
                         period_type: str = 'days') -> datetime:
        """
        Get date that is a certain number of periods back
        
        Args:
            current_date: Current date
            periods: Number of periods to go back
            period_type: Type of period ('days', 'weeks', 'months', 'years')
            
        Returns:
            Lookback date
        """
        if period_type == 'days':
            return current_date - timedelta(days=periods)
        elif period_type == 'weeks':
            return current_date - timedelta(weeks=periods)
        elif period_type == 'months':
            # Approximate months as 30 days
            return current_date - timedelta(days=periods * 30)
        elif period_type == 'years':
            return current_date.replace(year=current_date.year - periods)
        else:
            raise ValueError(f"Unsupported period type: {period_type}")
    
    @staticmethod
    def get_trading_day_offset(date: datetime, offset: int) -> datetime:
        """
        Get trading day with offset (skipping weekends)
        
        Args:
            date: Base date
            offset: Number of trading days to offset (positive for future, negative for past)
            
        Returns:
            Date with trading day offset
        """
        current_date = date
        days_moved = 0
        direction = 1 if offset > 0 else -1
        target_days = abs(offset)
        
        while days_moved < target_days:
            current_date += timedelta(days=direction)
            # Skip weekends
            if current_date.weekday() < 5:  # Monday=0, Friday=4
                days_moved += 1
        
        return current_date
    
    @staticmethod
    def is_trading_day(date: datetime) -> bool:
        """
        Check if date is a trading day (weekday)
        
        Args:
            date: Date to check
            
        Returns:
            True if trading day, False otherwise
        """
        return date.weekday() < 5
    
    @staticmethod
    def get_nearest_trading_day(date: datetime, direction: str = 'forward') -> datetime:
        """
        Get nearest trading day to given date
        
        Args:
            date: Input date
            direction: 'forward' or 'backward'
            
        Returns:
            Nearest trading day
        """
        if DateUtils.is_trading_day(date):
            return date
        
        offset = 1 if direction == 'forward' else -1
        current_date = date
        
        while not DateUtils.is_trading_day(current_date):
            current_date += timedelta(days=offset)
        
        return current_date
    
    @staticmethod
    def get_fiscal_year_end(date: datetime, fiscal_year_end_month: int = 12) -> datetime:
        """
        Get fiscal year end date for a given date
        
        Args:
            date: Input date
            fiscal_year_end_month: Month when fiscal year ends (1-12)
            
        Returns:
            Fiscal year end date
        """
        if date.month <= fiscal_year_end_month:
            # Current calendar year
            fiscal_year = date.year
        else:
            # Next calendar year
            fiscal_year = date.year + 1
        
        # Last day of fiscal year end month
        if fiscal_year_end_month == 12:
            return datetime(fiscal_year, 12, 31)
        else:
            next_month = datetime(fiscal_year, fiscal_year_end_month + 1, 1)
            return next_month - timedelta(days=1)
    
    @staticmethod
    def get_period_returns_dates(end_date: datetime, 
                               periods: List[int]) -> List[Tuple[datetime, int]]:
        """
        Get start dates for calculating returns over different periods
        
        Args:
            end_date: End date for returns calculation
            periods: List of periods in trading days
            
        Returns:
            List of tuples (start_date, period)
        """
        dates = []
        for period in periods:
            start_date = DateUtils.get_trading_day_offset(end_date, -period)
            dates.append((start_date, period))
        
        return dates
    
    @staticmethod
    def format_date_for_api(date: datetime, format_type: str = 'yahoo') -> str:
        """
        Format date for different API requirements
        
        Args:
            date: Date to format
            format_type: API type ('yahoo', 'alpha_vantage')
            
        Returns:
            Formatted date string
        """
        if format_type == 'yahoo':
            return date.strftime('%Y-%m-%d')
        elif format_type == 'alpha_vantage':
            return date.strftime('%Y-%m-%d')
        else:
            return date.strftime('%Y-%m-%d')
    
    @staticmethod
    def get_data_vintage_date(current_date: datetime, 
                            lag_days: int = 45) -> datetime:
        """
        Get the date for which fundamental data would have been available
        
        Args:
            current_date: Current analysis date
            lag_days: Days to lag for data availability
            
        Returns:
            Data vintage date
        """
        return current_date - timedelta(days=lag_days)
