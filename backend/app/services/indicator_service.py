# 技术指标计算服务
# 使用Pandas计算各种技术分析指标

import pandas as pd
import numpy as np
from app.services.stock_service import StockService
import json


class IndicatorService:
    """技术指标计算服务类"""

    def __init__(self):
        self.stock_service = StockService()

    def calculate_indicators(self, code, period='daily'):
        """
        计算股票的技术指标

        Args:
            code: 股票代码
            period: 周期类型

        Returns:
            dict: 包含所有指标数据的字典
        """
        # 获取历史数据
        kline_data = self.stock_service.get_history_kline(code, period)
        df = pd.DataFrame(kline_data.get('data', []))

        if df.empty:
            return self._get_default_indicators()

        # 确保数据按日期排序
        df = df.sort_values('date')

        # 计算各种指标
        result = {
            'code': code,
            'period': period,
            'basic': self._calculate_basic_indicators(df),
            'ma': self._calculate_moving_averages(df),
            'ema': self._calculate_ema(df),
            'macd': self._calculate_macd(df),
            'kdj': self._calculate_kdj(df),
            'rsi': self._calculate_rsi(df),
            'boll': self._calculate_bollinger_bands(df),
            'volume': self._calculate_volume_indicators(df),
        }

        return result

    def _calculate_basic_indicators(self, df):
        """计算基础指标"""
        if df.empty:
            return {}

        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else latest

        return {
            'price': float(latest.get('close', 0)),
            'open': float(latest.get('open', 0)),
            'high': float(latest.get('high', 0)),
            'low': float(latest.get('low', 0)),
            'volume': float(latest.get('volume', 0)),
            'change_pct': ((float(latest.get('close', 0)) / float(prev.get('close', 1))) - 1) * 100 if float(prev.get('close', 1)) > 0 else 0,
        }

    def _calculate_moving_averages(self, df):
        """计算移动平均线"""
        if df.empty or 'close' not in df.columns:
            return {}

        close = df['close']

        ma = {
            'ma5': float(close.rolling(window=5).mean().iloc[-1]) if len(close) >= 5 else None,
            'ma10': float(close.rolling(window=10).mean().iloc[-1]) if len(close) >= 10 else None,
            'ma20': float(close.rolling(window=20).mean().iloc[-1]) if len(close) >= 20 else None,
            'ma60': float(close.rolling(window=60).mean().iloc[-1]) if len(close) >= 60 else None,
            'ma120': float(close.rolling(window=120).mean().iloc[-1]) if len(close) >= 120 else None,
            'ma250': float(close.rolling(window=250).mean().iloc[-1]) if len(close) >= 250 else None,
        }

        # 计算均线的短期趋势
        if len(close) >= 5:
            ma['trend'] = 'up' if ma['ma5'] > ma['ma10'] else 'down'

        return ma

    def _calculate_ema(self, df):
        """计算指数移动平均线"""
        if df.empty or 'close' not in df.columns:
            return {}

        close = df['close']

        ema = {
            'ema12': float(close.ewm(span=12, adjust=False).mean().iloc[-1]) if len(close) >= 12 else None,
            'ema26': float(close.ewm(span=26, adjust=False).mean().iloc[-1]) if len(close) >= 26 else None,
        }

        return ema

    def _calculate_macd(self, df):
        """计算MACD指标"""
        if df.empty or 'close' not in df.columns or len(df) < 26:
            return {}

        close = df['close']

        # 计算EMA12和EMA26
        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()

        # 计算DIF和DEA
        dif = ema12 - ema26
        dea = dif.ewm(span=9, adjust=False).mean()

        # 计算MACD柱
        macd_bar = (dif - dea) * 2

        latest_idx = -1

        return {
            'dif': float(dif.iloc[latest_idx]),
            'dea': float(dea.iloc[latest_idx]),
            'macd': float(macd_bar.iloc[latest_idx]),
            'dif_prev': float(dif.iloc[-2]) if len(dif) > 1 else None,
            'dea_prev': float(dea.iloc[-2]) if len(dea) > 1 else None,
            'cross': 'golden' if dif.iloc[-1] > dea.iloc[-1] and dif.iloc[-2] <= dea.iloc[-2] else
                     'death' if dif.iloc[-1] < dea.iloc[-1] and dif.iloc[-2] >= dea.iloc[-2] else 'none'
        }

    def _calculate_kdj(self, df):
        """计算KDJ指标"""
        if df.empty or len(df) < 9:
            return {}

        # 计算RSV
        low_list = df['low'].rolling(window=9).min()
        high_list = df['high'].rolling(window=9).max()

        rsv = (df['close'] - low_list) / (high_list - low_list) * 100

        # 计算K、D、J值
        k = rsv.ewm(com=2, adjust=False).mean()
        d = k.ewm(com=2, adjust=False).mean()
        j = 3 * k - 2 * d

        latest_idx = -1

        return {
            'k': float(k.iloc[latest_idx]),
            'd': float(d.iloc[latest_idx]),
            'j': float(j.iloc[latest_idx]),
            'k_prev': float(k.iloc[-2]) if len(k) > 1 else None,
            'd_prev': float(d.iloc[-2]) if len(d) > 1 else None,
            'status': 'overbought' if k.iloc[-1] > 80 else 'oversold' if k.iloc[-1] < 20 else 'normal',
            'cross': 'golden' if k.iloc[-1] > d.iloc[-1] and k.iloc[-2] <= d.iloc[-2] else
                     'death' if k.iloc[-1] < d.iloc[-1] and k.iloc[-2] >= d.iloc[-2] else 'none'
        }

    def _calculate_rsi(self, df):
        """计算RSI指标"""
        if df.empty or len(df) < 6:
            return {}

        close = df['close']

        # 计算价格变动
        delta = close.diff()

        # 分离涨跌
        gain = (delta.where(delta > 0, 0)).rolling(window=6).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=6).mean()

        # 计算RS和RSI
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        latest_idx = -1

        return {
            'rsi_6': float(rsi.iloc[latest_idx]) if len(rsi) >= 6 else None,
            'rsi_12': float(close.diff().rolling(12).apply(lambda x: 100 - (100 / (1 + x.where(x > 0, 0).mean() / (-x.where(x < 0, 0).mean())))).iloc[-1]) if len(close) >= 12 else None,
            'status': 'overbought' if rsi.iloc[-1] > 70 else 'oversold' if rsi.iloc[-1] < 30 else 'normal'
        }

    def _calculate_bollinger_bands(self, df):
        """计算布林带指标"""
        if df.empty or len(df) < 20:
            return {}

        close = df['close']

        # 计算中轨、上轨、下轨
        middle = close.rolling(window=20).mean()
        std = close.rolling(window=20).std()

        upper = middle + 2 * std
        lower = middle - 2 * std

        # 计算%b和带宽
        pb = (close - lower) / (upper - lower)
        bandwidth = (upper - lower) / middle * 100

        latest_idx = -1

        return {
            'upper': float(upper.iloc[latest_idx]),
            'middle': float(middle.iloc[latest_idx]),
            'lower': float(lower.iloc[latest_idx]),
            'pb': float(pb.iloc[latest_idx]),
            'bandwidth': float(bandwidth.iloc[latest_idx]),
            'position': 'above' if close.iloc[-1] > upper.iloc[-1] else
                       'below' if close.iloc[-1] < lower.iloc[-1] else 'middle'
        }

    def _calculate_volume_indicators(self, df):
        """计算成交量指标"""
        if df.empty or 'volume' not in df.columns:
            return {}

        volume = df['volume']

        return {
            'volume': float(volume.iloc[-1]),
            'volume_ma5': float(volume.rolling(window=5).mean().iloc[-1]) if len(volume) >= 5 else None,
            'volume_ma10': float(volume.rolling(window=10).mean().iloc[-1]) if len(volume) >= 10 else None,
            'volume_ratio': float(volume.iloc[-1] / volume.rolling(window=5).mean().iloc[-1]) if len(volume) >= 5 and volume.rolling(window=5).mean().iloc[-1] > 0 else 1.0,
        }

    def _get_default_indicators(self):
        """获取默认指标值"""
        return {
            'code': '',
            'period': 'daily',
            'basic': {'price': 0, 'change_pct': 0},
            'ma': {},
            'ema': {},
            'macd': {},
            'kdj': {},
            'rsi': {},
            'boll': {},
            'volume': {},
        }

    def get_indicator_options(self):
        """获取所有可用的指标选项"""
        return {
            'basic': [
                {'value': 'price', 'label': '当前价格'},
                {'value': 'change_pct', 'label': '涨跌幅'},
                {'value': 'volume', 'label': '成交量'},
                {'value': 'turnover', 'label': '换手率'},
                {'value': 'pe_ttm', 'label': '市盈率TTM'},
                {'value': 'pb', 'label': '市净率'},
                {'value': 'market_cap', 'label': '总市值'},
                {'value': 'float_cap', 'label': '流通市值'},
            ],
            'ma': [
                {'value': 'ma5', 'label': 'MA5'},
                {'value': 'ma10', 'label': 'MA10'},
                {'value': 'ma20', 'label': 'MA20'},
                {'value': 'ma60', 'label': 'MA60'},
                {'value': 'ma120', 'label': 'MA120'},
                {'value': 'ma250', 'label': 'MA250'},
            ],
            'macd': [
                {'value': 'dif', 'label': 'DIF'},
                {'value': 'dea', 'label': 'DEA'},
                {'value': 'macd', 'label': 'MACD柱'},
            ],
            'kdj': [
                {'value': 'k', 'label': 'K值'},
                {'value': 'd', 'label': 'D值'},
                {'value': 'j', 'label': 'J值'},
            ],
            'rsi': [
                {'value': 'rsi_6', 'label': 'RSI(6)'},
                {'value': 'rsi_12', 'label': 'RSI(12)'},
            ],
            'boll': [
                {'value': 'upper', 'label': '上轨'},
                {'value': 'middle', 'label': '中轨'},
                {'value': 'lower', 'label': '下轨'},
            ],
            'volume': [
                {'value': 'volume', 'label': '成交量'},
                {'value': 'volume_ma5', 'label': '量均线5日'},
                {'value': 'volume_ratio', 'label': '量比'},
            ],
        }

    def get_operator_options(self):
        """获取比较操作符选项"""
        return [
            {'value': '>', 'label': '大于'},
            {'value': '<', 'label': '小于'},
            {'value': '>=', 'label': '大于等于'},
            {'value': '<=', 'label': '小于等于'},
            {'value': '==', 'label': '等于'},
            {'value': '!=', 'label': '不等于'},
            {'value': 'between', 'label': '介于'},
            {'value': 'cross_above', 'label': '上穿'},
            {'value': 'cross_below', 'label': '下穿'},
        ]
