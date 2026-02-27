# 选股服务
# 负责执行股票筛选逻辑

import pandas as pd
import numpy as np
from app.services.stock_service import StockService
from app.services.indicator_service import IndicatorService


class ScreenerService:
    """选股服务类"""

    def __init__(self, stock_service: StockService, indicator_service: IndicatorService):
        self.stock_service = stock_service
        self.indicator_service = indicator_service
        self.cache = {}
        self.cache_timeout = 300  # 缓存5分钟

    def screen_stocks(self, conditions, market='all', limit=100):
        """
        执行股票筛选

        Args:
            conditions: 筛选条件列表，每个条件为 {'field': '字段名', 'op': '操作符', 'value': '值'}
            market: 市场类型 (all, sh, sz)
            limit: 返回结果数量限制

        Returns:
            list: 符合条件的股票列表
        """
        # 获取股票列表
        stocks = self.stock_service.get_stock_list(market)

        if not stocks:
            return []

        # 获取所有股票的实时数据（包含基本面数据）
        all_quotes = self.stock_service.get_realtime_quotes(
            [s['code'] for s in stocks]
        )

        # 转换为DataFrame便于处理
        quotes_df = pd.DataFrame(all_quotes)

        if quotes_df.empty:
            return []

        # 为每只股票添加技术指标（这里简化处理，只计算部分指标）
        results = []
        for quote in all_quotes:
            stock_data = quote.copy()

            # 添加默认指标值
            stock_data.update({
                'ma5': None,
                'ma10': None,
                'ma20': None,
                'ma60': None,
                'macd_dif': None,
                'macd_dea': None,
                'macd_cross': 'none',
                'kdj_k': None,
                'kdj_d': None,
                'kdj_j': None,
                'kdj_cross': 'none',
                'rsi_6': None,
                'rsi_status': 'normal',
                'volume_ratio': 1.0,
            })

            results.append(stock_data)

        # 转换为DataFrame
        results_df = pd.DataFrame(results)

        # 应用筛选条件
        filtered_df = self._apply_conditions(results_df, conditions)

        # 排序（按涨跌幅降序）
        filtered_df = filtered_df.sort_values('change_pct', ascending=False)

        # 限制返回数量
        return filtered_df.head(limit).to_dict('records')

    def _apply_conditions(self, df, conditions):
        """
        应用筛选条件

        Args:
            df: 股票数据DataFrame
            conditions: 条件列表

        Returns:
            DataFrame: 过滤后的数据
        """
        if not conditions:
            return df

        # 逐个应用条件
        for condition in conditions:
            field = condition.get('field')
            operator = condition.get('op')
            value = condition.get('value')

            if not all([field, operator]):
                continue

            # 处理字段名映射
            field = self._map_field_name(field)

            if field not in df.columns:
                continue

            try:
                # 根据操作符进行过滤
                if operator == '>':
                    df = df[pd.to_numeric(df[field], errors='coerce') > float(value)]
                elif operator == '<':
                    df = df[pd.to_numeric(df[field], errors='coerce') < float(value)]
                elif operator == '>=':
                    df = df[pd.to_numeric(df[field], errors='coerce') >= float(value)]
                elif operator == '<=':
                    df = df[pd.to_numeric(df[field], errors='coerce') <= float(value)]
                elif operator == '==':
                    df = df[pd.to_numeric(df[field], errors='coerce') == float(value)]
                elif operator == '!=':
                    df = df[pd.to_numeric(df[field], errors='coerce') != float(value)]
                elif operator == 'between':
                    # value应该是 [min, max] 格式
                    if isinstance(value, list) and len(value) == 2:
                        val = pd.to_numeric(df[field], errors='coerce')
                        df = df[(val >= value[0]) & (val <= value[1])]
                elif operator == 'cross_above':
                    # 上穿条件（如MA5上穿MA10）
                    df = df[df.get('ma_cross', '') == 'golden']
                elif operator == 'cross_below':
                    # 下穿条件
                    df = df[df.get('ma_cross', '') == 'death']
                elif operator == 'is_null':
                    # 为空
                    df = df[df[field].isna()]
                elif operator == 'not_null':
                    # 不为空
                    df = df[df[field].notna()]

            except Exception as e:
                print(f"应用条件失败: {field} {operator} {value}, 错误: {e}")
                continue

        return df

    def _map_field_name(self, field):
        """映射字段名到数据中的实际字段"""
        field_map = {
            'pe_ttm': 'pe_ttm',
            'pb': 'pb',
            'roe': 'roe',
            'market_cap': 'market_cap',
            'float_cap': 'float_cap',
            'volume': 'volume',
            'turnover': 'turnover',
            'change_pct': 'change_pct',
            'price': 'price',
            'amplitude': 'amplitude',
            'volume_ratio': 'volume_ratio',
            'ma5': 'ma5',
            'ma10': 'ma10',
            'ma20': 'ma20',
            'ma60': 'ma60',
            'macd_dif': 'macd_dif',
            'macd_dea': 'macd_dea',
            'kdj_k': 'kdj_k',
            'kdj_d': 'kdj_d',
            'rsi_6': 'rsi_6',
        }
        return field_map.get(field, field)

    def get_condition_fields(self):
        """获取可选的筛选字段"""
        return [
            # 基础字段
            {'category': '价格相关', 'fields': [
                {'value': 'price', 'label': '当前价格', 'type': 'number'},
                {'value': 'change_pct', 'label': '涨跌幅(%)', 'type': 'number'},
                {'value': 'amplitude', 'label': '振幅(%)', 'type': 'number'},
                {'value': 'turnover', 'label': '换手率(%)', 'type': 'number'},
            ]},
            # 基本面
            {'category': '基本面', 'fields': [
                {'value': 'pe_ttm', 'label': '市盈率TTM', 'type': 'number'},
                {'value': 'pb', 'label': '市净率', 'type': 'number'},
                {'value': 'market_cap', 'label': '总市值(亿)', 'type': 'number'},
                {'value': 'float_cap', 'label': '流通市值(亿)', 'type': 'number'},
            ]},
            # 技术指标 - 均线
            {'category': '均线指标', 'fields': [
                {'value': 'ma5', 'label': 'MA5', 'type': 'number'},
                {'value': 'ma10', 'label': 'MA10', 'type': 'number'},
                {'value': 'ma20', 'label': 'MA20', 'type': 'number'},
                {'value': 'ma60', 'label': 'MA60', 'type': 'number'},
                {'value': 'ma_cross', 'label': '均线金叉/死叉', 'type': 'enum', 'options': ['golden', 'death']},
            ]},
            # 技术指标 - MACD
            {'category': 'MACD指标', 'fields': [
                {'value': 'macd_dif', 'label': 'DIF值', 'type': 'number'},
                {'value': 'macd_dea', 'label': 'DEA值', 'type': 'number'},
                {'value': 'macd_cross', 'label': 'MACD交叉', 'type': 'enum', 'options': ['golden', 'death']},
            ]},
            # 技术指标 - KDJ
            {'category': 'KDJ指标', 'fields': [
                {'value': 'kdj_k', 'label': 'K值', 'type': 'number'},
                {'value': 'kdj_d', 'label': 'D值', 'type': 'number'},
                {'value': 'kdj_j', 'label': 'J值', 'type': 'number'},
                {'value': 'kdj_cross', 'label': 'KDJ交叉', 'type': 'enum', 'options': ['golden', 'death']},
            ]},
            # 技术指标 - RSI
            {'category': 'RSI指标', 'fields': [
                {'value': 'rsi_6', 'label': 'RSI(6)', 'type': 'number'},
            ]},
            # 成交量
            {'category': '成交量', 'fields': [
                {'value': 'volume', 'label': '成交量(手)', 'type': 'number'},
                {'value': 'volume_ratio', 'label': '量比', 'type': 'number'},
            ]},
        ]

    def get_operators(self):
        """获取可选的操作符"""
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
            {'value': 'is_null', 'label': '为空'},
            {'value': 'not_null', 'label': '不为空'},
        ]
