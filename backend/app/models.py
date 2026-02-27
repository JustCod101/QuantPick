# 数据库模型定义
# 使用SQLAlchemy定义数据表结构

from datetime import datetime
from app import db


class Strategy(db.Model):
    """选股策略模型"""
    __tablename__ = 'strategies'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    logic = db.Column(db.Text)  # JSON格式存储策略逻辑
    is_public = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class WatchlistGroup(db.Model):
    """自选股分组模型"""
    __tablename__ = 'watchlist_groups'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class WatchlistStock(db.Model):
    """自选股模型"""
    __tablename__ = 'watchlist_stocks'

    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('watchlist_groups.id'), nullable=False)
    stock_code = db.Column(db.String(20), nullable=False)
    stock_name = db.Column(db.String(100))
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

    group = db.relationship('WatchlistGroup', backref='stocks')


class Alert(db.Model):
    """告警配置模型"""
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False)
    stock_code = db.Column(db.String(20))  # 空字符串表示监控全部
    alert_type = db.Column(db.String(50), nullable=False)  # price, indicator, volume
    condition = db.Column(db.Text)  # JSON格式存储告警条件
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AlertLog(db.Model):
    """告警日志模型"""
    __tablename__ = 'alert_logs'

    id = db.Column(db.Integer, primary_key=True)
    alert_id = db.Column(db.Integer, db.ForeignKey('alerts.id'), nullable=False)
    stock_code = db.Column(db.String(20), nullable=False)
    stock_name = db.Column(db.String(100))
    condition = db.Column(db.String(200))
    trigger_time = db.Column(db.DateTime, default=datetime.utcnow)
    trigger_price = db.Column(db.Float)
    is_read = db.Column(db.Boolean, default=False)

    alert = db.relationship('Alert', backref='logs')


class BacktestResult(db.Model):
    """回测结果模型"""
    __tablename__ = 'backtest_results'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(100), nullable=False)
    strategy_id = db.Column(db.Integer, db.ForeignKey('strategies.id'))
    start_date = db.Column(db.String(20))
    end_date = db.Column(db.String(20))
    initial_capital = db.Column(db.Float, default=1000000)
    final_capital = db.Column(db.Float)
    total_return = db.Column(db.Float)  # 百分比
    max_drawdown = db.Column(db.Float)  # 百分比
    win_rate = db.Column(db.Float)  # 百分比
    sharpe_ratio = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    strategy = db.relationship('Strategy', backref='backtest_results')
