# 股票数据服务
# 负责获取股票行情数据和市场信息

import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json


class StockService:
    """股票数据服务类"""

    def __init__(self):
        self.cache = {}
        self.cache_timeout = 60  # 缓存60秒

    def get_realtime_quotes(self, codes):
        """
        获取实时行情数据

        Args:
            codes: 股票代码列表，如 ['000001', '600519']

        Returns:
            list: 股票行情数据列表
        """
        if not codes:
            return []

        try:
            # 使用akshare获取实时行情
            df = ak.stock_zh_a_spot_em()

            # 筛选指定股票
            if codes and codes != ['000001', '399001', '399006']:
                df = df[df['代码'].isin(codes)]

            results = []
            for _, row in df.iterrows():
                results.append({
                    'code': row.get('代码', ''),
                    'name': row.get('名称', ''),
                    'price': float(row.get('最新价', 0)) if pd.notna(row.get('最新价')) else 0,
                    'change_pct': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅')) else 0,
                    'change_amount': float(row.get('涨跌额', 0)) if pd.notna(row.get('涨跌额')) else 0,
                    'volume': float(row.get('成交量', 0)) if pd.notna(row.get('成交量')) else 0,
                    'amount': float(row.get('成交额', 0)) if pd.notna(row.get('成交额')) else 0,
                    'amplitude': float(row.get('振幅', 0)) if pd.notna(row.get('振幅')) else 0,
                    'high': float(row.get('最高', 0)) if pd.notna(row.get('最高')) else 0,
                    'low': float(row.get('最低', 0)) if pd.notna(row.get('最低')) else 0,
                    'open': float(row.get('今开', 0)) if pd.notna(row.get('今开')) else 0,
                    'pre_close': float(row.get('昨收', 0)) if pd.notna(row.get('昨收')) else 0,
                    'turnover': float(row.get('换手率', 0)) if pd.notna(row.get('换手率')) else 0,
                    'pe_ttm': float(row.get('市盈率-TTM', 0)) if pd.notna(row.get('市盈率-TTM')) else None,
                    'pb': float(row.get('市净率', 0)) if pd.notna(row.get('市净率')) else None,
                    'market_cap': float(row.get('总市值', 0)) if pd.notna(row.get('总市值')) else None,
                    'float_cap': float(row.get('流通市值', 0)) if pd.notna(row.get('流通市值')) else None,
                })

            return results

        except Exception as e:
            print(f"获取实时行情失败: {e}")
            # 返回模拟数据作为后备
            return self._get_mock_quotes(codes)

    def get_history_kline(self, code, period='daily', start_date=None, end_date=None):
        """
        获取历史K线数据

        Args:
            code: 股票代码
            period: 周期类型 (daily, weekly, monthly, 1/5/15/30/60分钟)
            start_date: 开始日期，格式YYYYMMDD
            end_date: 结束日期，格式YYYYMMDD

        Returns:
            dict: K线数据
        """
        try:
            # 格式化日期
            if not end_date:
                end_date = datetime.now().strftime('%Y%m%d')
            if not start_date:
                start_date = (datetime.now() - timedelta(days=365)).strftime('%Y%m%d')

            # 获取日K线数据
            df = ak.stock_zh_a_hist(symbol=code, period='daily',
                                   start_date=start_date, end_date=end_date,
                                   adjust='qfq')

            # 转换数据格式
            kline_data = []
            for _, row in df.iterrows():
                kline_data.append({
                    'date': str(row.get('日期', '')),
                    'open': float(row.get('开盘', 0)),
                    'high': float(row.get('最高', 0)),
                    'low': float(row.get('最低', 0)),
                    'close': float(row.get('收盘', 0)),
                    'volume': float(row.get('成交量', 0)),
                    'amount': float(row.get('成交额', 0)),
                })

            return {
                'code': code,
                'period': period,
                'data': kline_data
            }

        except Exception as e:
            print(f"获取K线数据失败: {e}")
            return {'code': code, 'period': period, 'data': []}

    def get_stock_list(self, market='all'):
        """
        获取股票列表

        Args:
            market: 市场类型 (all, sh, sz)

        Returns:
            list: 股票基本信息列表
        """
        try:
            df = ak.stock_zh_a_spot_em()

            if market == 'sh':
                df = df[df['代码'].str.startswith('6')]
            elif market == 'sz':
                df = df[df['代码'].str.startswith(('0', '3'))]

            stocks = []
            for _, row in df.iterrows():
                stocks.append({
                    'code': row.get('代码', ''),
                    'name': row.get('名称', ''),
                    'price': float(row.get('最新价', 0)) if pd.notna(row.get('最新价')) else 0,
                    'change_pct': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅')) else 0,
                    'pe_ttm': float(row.get('市盈率-TTM', 0)) if pd.notna(row.get('市盈率-TTM')) else None,
                    'pb': float(row.get('市净率', 0)) if pd.notna(row.get('市净率')) else None,
                })

            return stocks

        except Exception as e:
            print(f"获取股票列表失败: {e}")
            return []

    def get_market_overview(self):
        """获取市场整体概况"""
        try:
            # 获取大盘指数数据
            df = ak.stock_zh_index_spot()

            overview = {
                'indices': [],
                'total_stocks': 0,
                'up_stocks': 0,
                'down_stocks': 0,
                'total_amount': 0,
            }

            # 主要指数
            major_indices = ['000001', '399001', '399006', '000300']
            major_names = {
                '000001': '上证指数',
                '399001': '深证成指',
                '399006': '创业板指',
                '000300': '沪深300'
            }

            for idx in major_indices:
                idx_data = df[df['代码'] == idx]
                if not idx_data.empty:
                    row = idx_data.iloc[0]
                    overview['indices'].append({
                        'code': idx,
                        'name': major_names.get(idx, idx),
                        'price': float(row.get('最新价', 0)) if pd.notna(row.get('最新价')) else 0,
                        'change_pct': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅')) else 0,
                    })

            # 涨跌统计
            all_stocks = self.get_stock_list()
            if all_stocks:
                overview['total_stocks'] = len(all_stocks)
                overview['up_stocks'] = len([s for s in all_stocks if s['change_pct'] > 0])
                overview['down_stocks'] = len([s for s in all_stocks if s['change_pct'] < 0])

            return overview

        except Exception as e:
            print(f"获取市场概况失败: {e}")
            return {'indices': [], 'total_stocks': 0}

    def get_sector_performance(self):
        """获取行业板块表现"""
        try:
            df = ak.stock_board_industry_name_em()

            sectors = []
            for _, row in df.iterrows():
                sectors.append({
                    'code': row.get('板块代码', ''),
                    'name': row.get('板块名称', ''),
                    'price': float(row.get('最新价', 0)) if pd.notna(row.get('最新价')) else 0,
                    'change_pct': float(row.get('涨跌幅', 0)) if pd.notna(row.get('涨跌幅')) else 0,
                    'volume': float(row.get('成交额', 0)) if pd.notna(row.get('成交额')) else 0,
                    'up_count': int(row.get('上涨', 0)) if pd.notna(row.get('上涨')) else 0,
                    'down_count': int(row.get('下跌', 0)) if pd.notna(row.get('下跌')) else 0,
                })

            # 按涨跌幅排序
            sectors.sort(key=lambda x: x['change_pct'], reverse=True)
            return sectors[:20]

        except Exception as e:
            print(f"获取板块表现失败: {e}")
            return []

    def get_stock_basic_info(self, code):
        """获取股票基本信息"""
        try:
            df = ak.stock_individual_info_em(symbol=code)

            info = {}
            for _, row in df.iterrows():
                item = row.get('item', '')
                value = row.get('value', '')
                if item and value:
                    info[item] = value

            return info

        except Exception as e:
            print(f"获取股票基本信息失败: {e}")
            return {}

    def _get_mock_quotes(self, codes):
        """获取模拟行情数据（当API失败时使用）"""
        results = []
        for code in codes:
            results.append({
                'code': code,
                'name': f'股票{code}',
                'price': 10.0,
                'change_pct': 0.0,
                'change_amount': 0.0,
                'volume': 1000000,
                'amount': 10000000,
                'amplitude': 0.0,
                'high': 10.0,
                'low': 10.0,
                'open': 10.0,
                'pre_close': 10.0,
                'turnover': 0.0,
                'pe_ttm': 15.0,
                'pb': 1.5,
                'market_cap': 10000000000,
                'float_cap': 5000000000,
            })
        return results
