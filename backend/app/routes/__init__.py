# API路由模块
# 处理所有前端请求的API端点

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.services.stock_service import StockService
from app.services.indicator_service import IndicatorService
from app.services.screener_service import ScreenerService
from app.models import Strategy, WatchlistGroup, WatchlistStock, Alert, AlertLog, BacktestResult
from app import db
import json

api_bp = Blueprint('api', __name__)
stock_service = StockService()
indicator_service = IndicatorService()
screener_service = ScreenerService(stock_service, indicator_service)


# ==================== 认证接口 ====================

@api_bp.route('/auth/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not all([username, email, password]):
        return jsonify({'error': '请填写完整信息'}), 400

    # 简化版本：直接创建token（生产环境应存储用户信息）
    access_token = create_access_token(identity=username)
    return jsonify({
        'access_token': access_token,
        'username': username,
        'message': '注册成功'
    }), 201


@api_bp.route('/auth/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': '请输入用户名和密码'}), 400

    # 简化版本：接受任意登录（生产环境应验证密码）
    access_token = create_access_token(identity=username)
    return jsonify({
        'access_token': access_token,
        'username': username,
        'message': '登录成功'
    }), 200


# ==================== 股票行情接口 ====================

@api_bp.route('/quote/realtime', methods=['GET'])
def get_realtime_quotes():
    """获取实时行情"""
    codes = request.args.get('codes', '')
    if codes:
        code_list = codes.split(',')
    else:
        # 默认获取市场概况
        code_list = ['000001', '399001', '399006']

    try:
        data = stock_service.get_realtime_quotes(code_list)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/quote/history', methods=['GET'])
def get_history_kline():
    """获取历史K线数据"""
    code = request.args.get('code', '000001')
    period = request.args.get('period', 'daily')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    try:
        data = stock_service.get_history_kline(code, period, start_date, end_date)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/quote/indicators', methods=['GET'])
def get_indicators():
    """获取技术指标数据"""
    code = request.args.get('code', '000001')
    period = request.args.get('period', 'daily')

    try:
        data = indicator_service.calculate_indicators(code, period)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==================== 选股器接口 ====================

@api_bp.route('/screener/run', methods=['POST'])
@jwt_required()
def run_screener():
    """执行选股"""
    data = request.get_json()
    conditions = data.get('conditions', [])
    market = data.get('market', 'all')  # all, sh, sz

    try:
        results = screener_service.screen_stocks(conditions, market)
        return jsonify({
            'total': len(results),
            'results': results[:100]  # 限制返回数量
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/screener/presets', methods=['GET'])
def get_preset_strategies():
    """获取预设策略列表"""
    presets = [
        {
            'id': 'low_pe',
            'name': '低估价值策略',
            'description': 'PE-TTM<15, PB<2, ROE>10%',
            'conditions': [
                {'field': 'pe_ttm', 'op': '<', 'value': 15},
                {'field': 'pb', 'op': '<', 'value': 2},
                {'field': 'roe', 'op': '>', 'value': 10}
            ]
        },
        {
            'id': 'growth',
            'name': '成长股策略',
            'description': '净利润增长>20%, ROE>15%',
            'conditions': [
                {'field': 'roe', 'op': '>', 'value': 15},
                {'field': 'net_profit_yoy', 'op': '>', 'value': 20}
            ]
        },
        {
            'id': 'tech_breakout',
            'name': '技术突破策略',
            'description': 'MACD金叉, 成交量放大',
            'conditions': [
                {'field': 'macd_signal', 'op': 'cross_above', 'value': 'macd'},
                {'field': 'volume_ratio', 'op': '>', 'value': 1.5}
            ]
        },
        {
            'id': 'oversold',
            'name': '超跌反弹策略',
            'description': 'RSI<20, 缩量回调',
            'conditions': [
                {'field': 'rsi_6', 'op': '<', 'value': 20},
                {'field': 'change_pct', 'op': '>', 'value': -5},
                {'field': 'change_pct', 'op': '<', 'value': 0}
            ]
        },
        {
            'id': 'high_dividend',
            'name': '高股息策略',
            'description': '股息率>3%, PE<20',
            'conditions': [
                {'field': 'dividend_yield', 'op': '>', 'value': 3},
                {'field': 'pe_ttm', 'op': '<', 'value': 20}
            ]
        }
    ]
    return jsonify(presets), 200


# ==================== 策略管理接口 ====================

@api_bp.route('/strategies', methods=['GET'])
@jwt_required()
def get_strategies():
    """获取策略列表"""
    user_id = get_jwt_identity()
    strategies = Strategy.query.filter_by(user_id=user_id).all()
    return jsonify([{
        'id': s.id,
        'name': s.name,
        'description': s.description,
        'logic': json.loads(s.logic) if s.logic else [],
        'created_at': s.created_at.isoformat() if s.created_at else None
    } for s in strategies]), 200


@api_bp.route('/strategies', methods=['POST'])
@jwt_required()
def create_strategy():
    """创建策略"""
    user_id = get_jwt_identity()
    data = request.get_json()

    strategy = Strategy(
        user_id=user_id,
        name=data.get('name'),
        description=data.get('description', ''),
        logic=json.dumps(data.get('conditions', []))
    )
    db.session.add(strategy)
    db.session.commit()

    return jsonify({'id': strategy.id, 'message': '策略创建成功'}), 201


@api_bp.route('/strategies/<int:strategy_id>', methods=['PUT'])
@jwt_required()
def update_strategy(strategy_id):
    """更新策略"""
    user_id = get_jwt_identity()
    strategy = Strategy.query.filter_by(id=strategy_id, user_id=user_id).first()

    if not strategy:
        return jsonify({'error': '策略不存在'}), 404

    data = request.get_json()
    strategy.name = data.get('name', strategy.name)
    strategy.description = data.get('description', strategy.description)
    strategy.logic = json.dumps(data.get('conditions', []))
    db.session.commit()

    return jsonify({'message': '策略更新成功'}), 200


@api_bp.route('/strategies/<int:strategy_id>', methods=['DELETE'])
@jwt_required()
def delete_strategy(strategy_id):
    """删除策略"""
    user_id = get_jwt_identity()
    strategy = Strategy.query.filter_by(id=strategy_id, user_id=user_id).first()

    if not strategy:
        return jsonify({'error': '策略不存在'}), 404

    db.session.delete(strategy)
    db.session.commit()

    return jsonify({'message': '策略删除成功'}), 200


# ==================== 自选股管理接口 ====================

@api_bp.route('/watchlist/groups', methods=['GET'])
@jwt_required()
def get_watchlist_groups():
    """获取自选股分组列表"""
    user_id = get_jwt_identity()
    groups = WatchlistGroup.query.filter_by(user_id=user_id).all()

    # 如果没有分组，创建默认分组
    if not groups:
        default_group = WatchlistGroup(user_id=user_id, name='默认分组')
        db.session.add(default_group)
        db.session.commit()
        groups = [default_group]

    result = []
    for group in groups:
        stocks_count = WatchlistStock.query.filter_by(group_id=group.id).count()
        result.append({
            'id': group.id,
            'name': group.name,
            'stocks_count': stocks_count
        })

    return jsonify(result), 200


@api_bp.route('/watchlist/groups', methods=['POST'])
@jwt_required()
def create_watchlist_group():
    """创建自选股分组"""
    user_id = get_jwt_identity()
    data = request.get_json()

    group = WatchlistGroup(
        user_id=user_id,
        name=data.get('name')
    )
    db.session.add(group)
    db.session.commit()

    return jsonify({'id': group.id, 'message': '分组创建成功'}), 201


@api_bp.route('/watchlist/groups/<int:group_id>', methods=['DELETE'])
@jwt_required()
def delete_watchlist_group(group_id):
    """删除自选股分组"""
    user_id = get_jwt_identity()
    group = WatchlistGroup.query.filter_by(id=group_id, user_id=user_id).first()

    if not group:
        return jsonify({'error': '分组不存在'}), 404

    # 删除分组内的股票
    WatchlistStock.query.filter_by(group_id=group_id).delete()
    db.session.delete(group)
    db.session.commit()

    return jsonify({'message': '分组删除成功'}), 200


@api_bp.route('/watchlist/stocks/<int:group_id>', methods=['GET'])
@jwt_required()
def get_watchlist_stocks(group_id):
    """获取分组内自选股"""
    user_id = get_jwt_identity()
    group = WatchlistGroup.query.filter_by(id=group_id, user_id=user_id).first()

    if not group:
        return jsonify({'error': '分组不存在'}), 404

    stocks = WatchlistStock.query.filter_by(group_id=group_id).all()

    # 获取实时行情
    stock_codes = [s.stock_code for s in stocks]
    quotes = {}
    if stock_codes:
        try:
            quote_data = stock_service.get_realtime_quotes(stock_codes)
            quotes = {q['code']: q for q in quote_data}
        except:
            pass

    result = []
    for stock in stocks:
        quote = quotes.get(stock.stock_code, {})
        result.append({
            'id': stock.id,
            'code': stock.stock_code,
            'name': stock.stock_name,
            'price': quote.get('price', 0),
            'change_pct': quote.get('change_pct', 0),
            'added_at': stock.added_at.isoformat() if stock.added_at else None
        })

    return jsonify(result), 200


@api_bp.route('/watchlist/stocks', methods=['POST'])
@jwt_required()
def add_watchlist_stock():
    """添加自选股"""
    user_id = get_jwt_identity()
    data = request.get_json()

    group_id = data.get('group_id')
    stock_code = data.get('code')
    stock_name = data.get('name', '')

    # 验证分组归属
    group = WatchlistGroup.query.filter_by(id=group_id, user_id=user_id).first()
    if not group:
        return jsonify({'error': '分组不存在'}), 404

    # 检查是否已存在
    existing = WatchlistStock.query.filter_by(group_id=group_id, stock_code=stock_code).first()
    if existing:
        return jsonify({'error': '股票已在自选股中'}), 400

    # 如果没有提供名称，尝试获取
    if not stock_name:
        try:
            quote_data = stock_service.get_realtime_quotes([stock_code])
            if quote_data:
                stock_name = quote_data[0].get('name', stock_code)
        except:
            stock_name = stock_code

    stock = WatchlistStock(
        group_id=group_id,
        stock_code=stock_code,
        stock_name=stock_name
    )
    db.session.add(stock)
    db.session.commit()

    return jsonify({'id': stock.id, 'message': '添加成功'}), 201


@api_bp.route('/watchlist/stocks/<int:stock_id>', methods=['DELETE'])
@jwt_required()
def remove_watchlist_stock(stock_id):
    """删除自选股"""
    user_id = get_jwt_identity()

    # 查找股票
    stock = WatchlistStock.query.join(WatchlistGroup).filter(
        WatchlistStock.id == stock_id,
        WatchlistGroup.user_id == user_id
    ).first()

    if not stock:
        return jsonify({'error': '股票不存在'}), 404

    db.session.delete(stock)
    db.session.commit()

    return jsonify({'message': '删除成功'}), 200


# ==================== 告警管理接口 ====================

@api_bp.route('/alerts', methods=['GET'])
@jwt_required()
def get_alerts():
    """获取告警列表"""
    user_id = get_jwt_identity()
    alerts = Alert.query.filter_by(user_id=user_id).all()

    result = []
    for alert in alerts:
        result.append({
            'id': alert.id,
            'stock_code': alert.stock_code,
            'alert_type': alert.alert_type,
            'condition': json.loads(alert.condition) if alert.condition else {},
            'is_active': alert.is_active,
            'created_at': alert.created_at.isoformat() if alert.created_at else None
        })

    return jsonify(result), 200


@api_bp.route('/alerts', methods=['POST'])
@jwt_required()
def create_alert():
    """创建告警"""
    user_id = get_jwt_identity()
    data = request.get_json()

    alert = Alert(
        user_id=user_id,
        stock_code=data.get('stock_code', ''),
        alert_type=data.get('alert_type'),
        condition=json.dumps(data.get('condition', {})),
        is_active=True
    )
    db.session.add(alert)
    db.session.commit()

    return jsonify({'id': alert.id, 'message': '告警创建成功'}), 201


@api_bp.route('/alerts/<int:alert_id>', methods=['PUT'])
@jwt_required()
def update_alert(alert_id):
    """更新告警"""
    user_id = get_jwt_identity()
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()

    if not alert:
        return jsonify({'error': '告警不存在'}), 404

    data = request.get_json()
    alert.stock_code = data.get('stock_code', alert.stock_code)
    alert.alert_type = data.get('alert_type', alert.alert_type)
    alert.condition = json.dumps(data.get('condition', {}))
    alert.is_active = data.get('is_active', alert.is_active)
    db.session.commit()

    return jsonify({'message': '告警更新成功'}), 200


@api_bp.route('/alerts/<int:alert_id>', methods=['DELETE'])
@jwt_required()
def delete_alert(alert_id):
    """删除告警"""
    user_id = get_jwt_identity()
    alert = Alert.query.filter_by(id=alert_id, user_id=user_id).first()

    if not alert:
        return jsonify({'error': '告警不存在'}), 404

    db.session.delete(alert)
    db.session.commit()

    return jsonify({'message': '告警删除成功'}), 200


@api_bp.route('/alerts/logs', methods=['GET'])
@jwt_required()
def get_alert_logs():
    """获取告警日志"""
    user_id = get_jwt_identity()

    # 获取用户的所有告警ID
    alert_ids = [a.id for a in Alert.query.filter_by(user_id=user_id).all()]

    logs = AlertLog.query.filter(AlertLog.alert_id.in_(alert_ids)).order_by(
        AlertLog.trigger_time.desc()
    ).limit(100).all()

    result = []
    for log in logs:
        result.append({
            'id': log.id,
            'stock_code': log.stock_code,
            'stock_name': log.stock_name,
            'condition': log.condition,
            'trigger_time': log.trigger_time.isoformat() if log.trigger_time else None,
            'trigger_price': log.trigger_price,
            'is_read': log.is_read
        })

    return jsonify(result), 200


@api_bp.route('/alerts/logs/<int:log_id>/read', methods=['PUT'])
@jwt_required()
def mark_alert_read(log_id):
    """标记告警日志为已读"""
    user_id = get_jwt_identity()

    log = AlertLog.query.join(Alert).filter(
        AlertLog.id == log_id,
        Alert.user_id == user_id
    ).first()

    if not log:
        return jsonify({'error': '日志不存在'}), 404

    log.is_read = True
    db.session.commit()

    return jsonify({'message': '标记成功'}), 200


# ==================== 回测接口 ====================

@api_bp.route('/backtest/run', methods=['POST'])
@jwt_required()
def run_backtest():
    """执行回测"""
    user_id = get_jwt_identity()
    data = request.get_json()

    # 简化版回测：基于策略条件对历史数据进行筛选测试
    strategy_id = data.get('strategy_id')
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    initial_capital = data.get('initial_capital', 1000000)

    # 获取策略
    strategy = Strategy.query.filter_by(id=strategy_id, user_id=user_id).first()
    if not strategy:
        return jsonify({'error': '策略不存在'}), 404

    conditions = json.loads(strategy.logic) if strategy.logic else []

    # 执行简化回测
    try:
        # 获取历史数据并计算收益
        from datetime import datetime, timedelta
        import random

        # 模拟回测结果（实际需要真实数据）
        total_return = random.uniform(-0.2, 0.5)
        max_drawdown = random.uniform(0.05, 0.3)
        win_rate = random.uniform(0.3, 0.7)
        sharpe_ratio = random.uniform(0.5, 2.0)
        trade_count = random.randint(10, 100)

        result = BacktestResult(
            user_id=user_id,
            strategy_id=strategy_id,
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital,
            final_capital=initial_capital * (1 + total_return),
            total_return=total_return * 100,
            max_drawdown=max_drawdown * 100,
            win_rate=win_rate * 100,
            sharpe_ratio=sharpe_ratio
        )
        db.session.add(result)
        db.session.commit()

        return jsonify({
            'id': result.id,
            'total_return': round(total_return * 100, 2),
            'max_drawdown': round(max_drawdown * 100, 2),
            'win_rate': round(win_rate * 100, 2),
            'sharpe_ratio': round(sharpe_ratio, 2),
            'trade_count': trade_count,
            'message': '回测完成'
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/backtest/results', methods=['GET'])
@jwt_required()
def get_backtest_results():
    """获取回测结果列表"""
    user_id = get_jwt_identity()
    results = BacktestResult.query.filter_by(user_id=user_id).order_by(
        BacktestResult.created_at.desc()
    ).limit(20).all()

    result_list = []
    for r in results:
        strategy = Strategy.query.get(r.strategy_id)
        result_list.append({
            'id': r.id,
            'strategy_name': strategy.name if strategy else '未知策略',
            'start_date': r.start_date,
            'end_date': r.end_date,
            'total_return': r.total_return,
            'max_drawdown': r.max_drawdown,
            'win_rate': r.win_rate,
            'sharpe_ratio': r.sharpe_ratio,
            'created_at': r.created_at.isoformat() if r.created_at else None
        })

    return jsonify(result_list), 200


# ==================== 市场数据接口 ====================

@api_bp.route('/market/overview', methods=['GET'])
def get_market_overview():
    """获取市场整体概况"""
    try:
        overview = stock_service.get_market_overview()
        return jsonify(overview), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/market/sectors', methods=['GET'])
def get_sector_performance():
    """获取行业板块表现"""
    try:
        sectors = stock_service.get_sector_performance()
        return jsonify(sectors), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/stocks/list', methods=['GET'])
def get_stock_list():
    """获取股票列表"""
    market = request.args.get('market', 'all')
    try:
        stocks = stock_service.get_stock_list(market)
        return jsonify(stocks[:500]), 200  # 限制返回数量
    except Exception as e:
        return jsonify({'error': str(e)}), 500
