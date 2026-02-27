// QuantPick - 个人量化选股终端
// 主应用组件

import { useState, useEffect, useCallback } from 'react';
import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  Search,
  GitBranch,
  TrendingUp,
  Star,
  Bell,
  Settings as SettingsIcon,
  Menu,
  X,
  RefreshCw,
  Play,
  Plus,
  Trash2,
  Save,
  BarChart3,
  Clock
} from 'lucide-react';
import { toast, Toaster } from 'sonner';

// API配置
const API_BASE = 'http://localhost:5000/api';

// 类型定义
interface Stock {
  code: string;
  name: string;
  price: number;
  change_pct: number;
  change_amount: number;
  volume: number;
  amount: number;
  turnover: number;
  pe_ttm: number | null;
  pb: number | null;
  market_cap: number | null;
  float_cap: number | null;
}

interface Strategy {
  id: number;
  name: string;
  description: string;
  conditions: Condition[];
}

interface Condition {
  field: string;
  op: string;
  value: any;
}

interface PresetStrategy {
  id: string;
  name: string;
  description: string;
  conditions: Condition[];
}

interface WatchlistGroup {
  id: number;
  name: string;
  stocks_count: number;
}

interface Alert {
  id: number;
  stock_code: string;
  alert_type: string;
  condition: any;
  is_active: boolean;
}

// 侧边栏组件
function Sidebar({ isOpen, setIsOpen }: { isOpen: boolean; setIsOpen: (v: boolean) => void }) {
  const location = useLocation();

  const navItems = [
    { path: '/', icon: LayoutDashboard, label: '仪表盘' },
    { path: '/screener', icon: Search, label: '选股器' },
    { path: '/strategy', icon: GitBranch, label: '策略构建' },
    { path: '/backtest', icon: TrendingUp, label: '回测分析' },
    { path: '/watchlist', icon: Star, label: '自选管理' },
    { path: '/alerts', icon: Bell, label: '告警中心' },
    { path: '/settings', icon: SettingsIcon, label: '设置' },
  ];

  return (
    <>
      {/* 移动端遮罩 */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* 侧边栏 */}
      <aside className={`
        fixed top-0 left-0 h-full w-60 bg-[#1E1E1E] border-r border-[#2D2D2D] z-50
        transform transition-transform duration-300 ease-in-out
        ${isOpen ? 'translate-x-0' : '-translate-x-full'}
        lg:translate-x-0
      `}>
        <div className="flex items-center justify-between h-16 px-4 border-b border-[#2D2D2D]">
          <h1 className="text-xl font-bold text-[#2962FF]">宽匠量化</h1>
          <button className="lg:hidden" onClick={() => setIsOpen(false)}>
            <X className="w-5 h-5 text-gray-400" />
          </button>
        </div>

        <nav className="p-4 space-y-2">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`
                  flex items-center gap-3 px-3 py-2.5 rounded-lg transition-colors
                  ${isActive
                    ? 'bg-[#2962FF] text-white'
                    : 'text-gray-400 hover:bg-[#2D2D2D] hover:text-white'
                  }
                `}
                onClick={() => setIsOpen(false)}
              >
                <item.icon className="w-5 h-5" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-[#2D2D2D]">
          <div className="text-xs text-gray-500">
            <p>QuantPick v1.0</p>
            <p>个人量化选股终端</p>
          </div>
        </div>
      </aside>
    </>
  );
}

// 仪表盘组件
function Dashboard() {
  const [marketOverview, setMarketOverview] = useState<any>(null);
  const [sectors, setSectors] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchData = useCallback(async () => {
    try {
      const [overviewRes, sectorsRes] = await Promise.all([
        fetch(`${API_BASE}/market/overview`),
        fetch(`${API_BASE}/market/sectors`)
      ]);

      const overviewData = await overviewRes.json();
      const sectorsData = await sectorsRes.json();

      setMarketOverview(overviewData);
      setSectors(sectorsData);
    } catch (error) {
      console.error('获取市场数据失败:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 60000);
    return () => clearInterval(interval);
  }, [fetchData]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <RefreshCw className="w-8 h-8 text-[#2962FF] animate-spin" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-white">市场概况</h2>
        <button
          onClick={fetchData}
          className="flex items-center gap-2 px-3 py-2 bg-[#2D2D2D] rounded-lg text-gray-300 hover:bg-[#3D3D3D] transition-colors"
        >
          <RefreshCw className="w-4 h-4" />
          刷新
        </button>
      </div>

      {/* 大盘指数 */}
      {marketOverview?.indices && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {marketOverview.indices.map((index: any) => (
            <div key={index.code} className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
              <div className="flex items-center justify-between mb-2">
                <span className="text-gray-400 text-sm">{index.name}</span>
                <span className="text-lg font-bold text-white">{index.price.toFixed(2)}</span>
              </div>
              <div className={`text-2xl font-bold ${index.change_pct >= 0 ? 'text-[#F63538]' : 'text-[#30CC5A]'}`}>
                {index.change_pct >= 0 ? '+' : ''}{index.change_pct.toFixed(2)}%
              </div>
            </div>
          ))}
        </div>
      )}

      {/* 市场统计 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">市场统计</h3>
        <div className="grid grid-cols-3 gap-4">
          <div>
            <p className="text-gray-400 text-sm">股票总数</p>
            <p className="text-2xl font-bold text-white">{marketOverview?.total_stocks || 0}</p>
          </div>
          <div>
            <p className="text-gray-400 text-sm">上涨</p>
            <p className="text-2xl font-bold text-[#F63538]">{marketOverview?.up_stocks || 0}</p>
          </div>
          <div>
            <p className="text-gray-400 text-sm">下跌</p>
            <p className="text-2xl font-bold text-[#30CC5A]">{marketOverview?.down_stocks || 0}</p>
          </div>
        </div>
      </div>

      {/* 板块表现 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">板块表现</h3>
        <div className="space-y-2">
          {sectors.slice(0, 10).map((sector: any) => (
            <div key={sector.code} className="flex items-center justify-between p-3 bg-[#252525] rounded-lg">
              <div className="flex items-center gap-3">
                <span className="text-white font-medium">{sector.name}</span>
              </div>
              <div className="flex items-center gap-4">
                <span className="text-gray-400 text-sm">
                  涨{sector.up_count} 跌{sector.down_count}
                </span>
                <span className={`font-bold ${sector.change_pct >= 0 ? 'text-[#F63538]' : 'text-[#30CC5A]'}`}>
                  {sector.change_pct >= 0 ? '+' : ''}{sector.change_pct.toFixed(2)}%
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// 选股器组件
function Screener() {
  const [presets, setPresets] = useState<PresetStrategy[]>([]);
  const [selectedPreset, setSelectedPreset] = useState<string>('');
  const [results, setResults] = useState<Stock[]>([]);
  const [loading, setLoading] = useState(false);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    fetchPresets();
  }, []);

  const fetchPresets = async () => {
    try {
      const res = await fetch(`${API_BASE}/screener/presets`);
      const data = await res.json();
      setPresets(data);
    } catch (error) {
      console.error('获取预设策略失败:', error);
    }
  };

  const handleRunScreener = async (conditions?: Condition[]) => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/screener/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          conditions: conditions || (selectedPreset ? presets.find(p => p.id === selectedPreset)?.conditions : []),
          market: 'all'
        })
      });
      const data = await res.json();
      setResults(data.results || []);
      setTotal(data.total || 0);
      toast.success(`筛选完成，共找到 ${data.total} 只股票`);
    } catch (error) {
      console.error('选股失败:', error);
      toast.error('选股失败，请重试');
    } finally {
      setLoading(false);
    }
  };

  const formatNumber = (num: number | null | undefined) => {
    if (num === null || num === undefined) return '-';
    if (num >= 100000000) return (num / 100000000).toFixed(2) + '亿';
    if (num >= 10000) return (num / 10000).toFixed(2) + '万';
    return num.toFixed(2);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold text-white">选股器</h2>
      </div>

      {/* 策略选择 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">选择筛选策略</h3>

        <div className="flex flex-wrap gap-3 mb-4">
          {presets.map(preset => (
            <button
              key={preset.id}
              onClick={() => setSelectedPreset(preset.id)}
              className={`px-4 py-2 rounded-lg transition-colors ${
                selectedPreset === preset.id
                  ? 'bg-[#2962FF] text-white'
                  : 'bg-[#2D2D2D] text-gray-300 hover:bg-[#3D3D3D]'
              }`}
            >
              {preset.name}
            </button>
          ))}
        </div>

        {selectedPreset && (
          <div className="mb-4 p-3 bg-[#252525] rounded-lg">
            <p className="text-gray-400 text-sm">{presets.find(p => p.id === selectedPreset)?.description}</p>
          </div>
        )}

        <button
          onClick={() => handleRunScreener()}
          disabled={loading || !selectedPreset}
          className="flex items-center gap-2 px-6 py-3 bg-[#2962FF] text-white rounded-lg hover:bg-[#1976D2] transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? <RefreshCw className="w-5 h-5 animate-spin" /> : <Play className="w-5 h-5" />}
          {loading ? '筛选中...' : '开始选股'}
        </button>
      </div>

      {/* 筛选结果 */}
      {results.length > 0 && (
        <div className="bg-[#1E1E1E] rounded-xl border border-[#2D2D2D]">
          <div className="p-4 border-b border-[#2D2D2D]">
            <h3 className="text-lg font-semibold text-white">
              筛选结果 <span className="text-gray-400 text-sm ml-2">(共 {total} 只)</span>
            </h3>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-[#252525]">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase">代码</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase">名称</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">价格</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">涨跌幅</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">成交量</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">成交额</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">换手率</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">市盈率TTM</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">市净率</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#2D2D2D]">
                {results.map(stock => (
                  <tr key={stock.code} className="hover:bg-[#252525] transition-colors">
                    <td className="px-4 py-3 text-white font-mono">{stock.code}</td>
                    <td className="px-4 py-3 text-white">{stock.name}</td>
                    <td className="px-4 py-3 text-right text-white font-mono">{stock.price.toFixed(2)}</td>
                    <td className={`px-4 py-3 text-right font-mono font-bold ${stock.change_pct >= 0 ? 'text-[#F63538]' : 'text-[#30CC5A]'}`}>
                      {stock.change_pct >= 0 ? '+' : ''}{stock.change_pct.toFixed(2)}%
                    </td>
                    <td className="px-4 py-3 text-right text-gray-300 font-mono">{formatNumber(stock.volume)}</td>
                    <td className="px-4 py-3 text-right text-gray-300 font-mono">{formatNumber(stock.amount)}</td>
                    <td className="px-4 py-3 text-right text-gray-300 font-mono">{stock.turnover?.toFixed(2) || '-'}%</td>
                    <td className="px-4 py-3 text-right text-gray-300 font-mono">{stock.pe_ttm?.toFixed(2) || '-'}</td>
                    <td className="px-4 py-3 text-right text-gray-300 font-mono">{stock.pb?.toFixed(2) || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

// 策略构建器组件
function StrategyBuilder() {
  const [strategies, setStrategies] = useState<Strategy[]>([]);
  const [newStrategy, setNewStrategy] = useState({ name: '', description: '', conditions: [] as Condition[] });
  const [editingId, setEditingId] = useState<number | null>(null);

  useEffect(() => {
    fetchStrategies();
  }, []);

  const fetchStrategies = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/strategies`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setStrategies(data);
      }
    } catch (error) {
      console.error('获取策略失败:', error);
    }
  };

  const handleSaveStrategy = async () => {
    if (!newStrategy.name) {
      toast.error('请输入策略名称');
      return;
    }

    try {
      const token = localStorage.getItem('token');
      const method = editingId ? 'PUT' : 'POST';
      const url = editingId ? `${API_BASE}/strategies/${editingId}` : `${API_BASE}/strategies`;

      const res = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(newStrategy)
      });

      if (res.ok) {
        toast.success(editingId ? '策略更新成功' : '策略创建成功');
        setNewStrategy({ name: '', description: '', conditions: [] });
        setEditingId(null);
        fetchStrategies();
      }
    } catch (error) {
      console.error('保存策略失败:', error);
      toast.error('保存策略失败');
    }
  };

  const handleDeleteStrategy = async (id: number) => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/strategies/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (res.ok) {
        toast.success('策略删除成功');
        fetchStrategies();
      }
    } catch (error) {
      console.error('删除策略失败:', error);
    }
  };

  const addCondition = () => {
    setNewStrategy(prev => ({
      ...prev,
      conditions: [...prev.conditions, { field: 'pe_ttm', op: '<', value: '' }]
    }));
  };

  const updateCondition = (index: number, updates: Partial<Condition>) => {
    setNewStrategy(prev => ({
      ...prev,
      conditions: prev.conditions.map((c, i) => i === index ? { ...c, ...updates } : c)
    }));
  };

  const removeCondition = (index: number) => {
    setNewStrategy(prev => ({
      ...prev,
      conditions: prev.conditions.filter((_, i) => i !== index)
    }));
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white">策略构建器</h2>

      {/* 创建/编辑策略 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">
          {editingId ? '编辑策略' : '新建策略'}
        </h3>

        <div className="space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-2">策略名称</label>
            <input
              type="text"
              value={newStrategy.name}
              onChange={e => setNewStrategy(prev => ({ ...prev, name: e.target.value }))}
              placeholder="输入策略名称"
              className="w-full px-4 py-2 bg-[#252525] border border-[#2D2D2D] rounded-lg text-white focus:outline-none focus:border-[#2962FF]"
            />
          </div>

          <div>
            <label className="block text-sm text-gray-400 mb-2">策略描述</label>
            <input
              type="text"
              value={newStrategy.description}
              onChange={e => setNewStrategy(prev => ({ ...prev, description: e.target.value }))}
              placeholder="输入策略描述"
              className="w-full px-4 py-2 bg-[#252525] border border-[#2D2D2D] rounded-lg text-white focus:outline-none focus:border-[#2962FF]"
            />
          </div>

          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-sm text-gray-400">筛选条件</label>
              <button
                onClick={addCondition}
                className="flex items-center gap-1 text-sm text-[#2962FF] hover:text-[#1976D2]"
              >
                <Plus className="w-4 h-4" />
                添加条件
              </button>
            </div>

            <div className="space-y-2">
              {newStrategy.conditions.map((condition, index) => (
                <div key={index} className="flex items-center gap-2 p-3 bg-[#252525] rounded-lg">
                  <select
                    value={condition.field}
                    onChange={e => updateCondition(index, { field: e.target.value })}
                    className="px-3 py-2 bg-[#1E1E1E] border border-[#2D2D2D] rounded-lg text-white"
                  >
                    <option value="pe_ttm">市盈率TTM</option>
                    <option value="pb">市净率</option>
                    <option value="change_pct">涨跌幅</option>
                    <option value="volume">成交量</option>
                    <option value="turnover">换手率</option>
                    <option value="market_cap">总市值</option>
                  </select>

                  <select
                    value={condition.op}
                    onChange={e => updateCondition(index, { op: e.target.value })}
                    className="px-3 py-2 bg-[#1E1E1E] border border-[#2D2D2D] rounded-lg text-white"
                  >
                    <option value=">">大于</option>
                    <option value="<">小于</option>
                    <option value=">=">大于等于</option>
                    <option value="<=">小于等于</option>
                    <option value="==">等于</option>
                  </select>

                  <input
                    type="text"
                    value={condition.value}
                    onChange={e => updateCondition(index, { value: e.target.value })}
                    placeholder="值"
                    className="flex-1 px-3 py-2 bg-[#1E1E1E] border border-[#2D2D2D] rounded-lg text-white"
                  />

                  <button
                    onClick={() => removeCondition(index)}
                    className="p-2 text-red-500 hover:bg-red-500/10 rounded-lg"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          </div>

          <div className="flex gap-3">
            <button
              onClick={handleSaveStrategy}
              className="flex items-center gap-2 px-4 py-2 bg-[#2962FF] text-white rounded-lg hover:bg-[#1976D2]"
            >
              <Save className="w-4 h-4" />
              保存策略
            </button>
            {editingId && (
              <button
                onClick={() => { setEditingId(null); setNewStrategy({ name: '', description: '', conditions: [] }); }}
                className="px-4 py-2 bg-[#2D2D2D] text-gray-300 rounded-lg hover:bg-[#3D3D3D]"
              >
                取消
              </button>
            )}
          </div>
        </div>
      </div>

      {/* 策略列表 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">我的策略</h3>

        {strategies.length === 0 ? (
          <p className="text-gray-400 text-center py-8">暂无策略，请创建新策略</p>
        ) : (
          <div className="space-y-3">
            {strategies.map(strategy => (
              <div key={strategy.id} className="flex items-center justify-between p-4 bg-[#252525] rounded-lg">
                <div>
                  <h4 className="text-white font-medium">{strategy.name}</h4>
                  <p className="text-gray-400 text-sm">{strategy.description}</p>
                  <p className="text-gray-500 text-xs mt-1">
                    条件数: {strategy.conditions?.length || 0}
                  </p>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={() => { setEditingId(strategy.id); setNewStrategy({ name: strategy.name, description: strategy.description, conditions: strategy.conditions }); }}
                    className="p-2 text-[#2962FF] hover:bg-[#2962FF]/10 rounded-lg"
                  >
                    <GitBranch className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => handleDeleteStrategy(strategy.id)}
                    className="p-2 text-red-500 hover:bg-red-500/10 rounded-lg"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

// 回测分析组件
function Backtest() {
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [strategies, setStrategies] = useState<Strategy[]>([]);
  const [selectedStrategy, setSelectedStrategy] = useState<number | null>(null);

  useEffect(() => {
    fetchStrategies();
    fetchResults();
  }, []);

  const fetchStrategies = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/strategies`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setStrategies(data);
      }
    } catch (error) {
      console.error('获取策略失败:', error);
    }
  };

  const fetchResults = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/backtest/results`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setResults(data);
      }
    } catch (error) {
      console.error('获取回测结果失败:', error);
    }
  };

  const handleRunBacktest = async () => {
    if (!selectedStrategy) {
      toast.error('请选择回测策略');
      return;
    }

    setLoading(true);
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/backtest/run`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          strategy_id: selectedStrategy,
          start_date: '20240101',
          end_date: '20241231',
          initial_capital: 1000000
        })
      });

      if (res.ok) {
        const data = await res.json();
        toast.success(`回测完成，总收益 ${data.total_return}%`);
        fetchResults();
      }
    } catch (error) {
      console.error('回测失败:', error);
      toast.error('回测失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white">回测分析</h2>

      {/* 回测配置 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">执行回测</h3>

        <div className="flex flex-wrap items-end gap-4">
          <div>
            <label className="block text-sm text-gray-400 mb-2">选择策略</label>
            <select
              value={selectedStrategy || ''}
              onChange={e => setSelectedStrategy(Number(e.target.value))}
              className="px-4 py-2 bg-[#252525] border border-[#2D2D2D] rounded-lg text-white"
            >
              <option value="">选择策略</option>
              {strategies.map(s => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>

          <button
            onClick={handleRunBacktest}
            disabled={loading || !selectedStrategy}
            className="flex items-center gap-2 px-6 py-2 bg-[#2962FF] text-white rounded-lg hover:bg-[#1976D2] disabled:opacity-50"
          >
            {loading ? <RefreshCw className="w-5 h-5 animate-spin" /> : <BarChart3 className="w-5 h-5" />}
            {loading ? '回测中...' : '开始回测'}
          </button>
        </div>
      </div>

      {/* 回测结果 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">回测历史</h3>

        {results.length === 0 ? (
          <p className="text-gray-400 text-center py-8">暂无回测记录</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-[#252525]">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase">策略</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase">时间范围</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">总收益率</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">最大回撤</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">胜率</th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase">夏普比率</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#2D2D2D]">
                {results.map(result => (
                  <tr key={result.id} className="hover:bg-[#252525]">
                    <td className="px-4 py-3 text-white">{result.strategy_name}</td>
                    <td className="px-4 py-3 text-gray-300">{result.start_date} ~ {result.end_date}</td>
                    <td className={`px-4 py-3 text-right font-bold ${result.total_return >= 0 ? 'text-[#F63538]' : 'text-[#30CC5A]'}`}>
                      {result.total_return?.toFixed(2) || '-'}%
                    </td>
                    <td className="px-4 py-3 text-right text-[#30CC5A]">
                      -{result.max_drawdown?.toFixed(2) || '-'}%
                    </td>
                    <td className="px-4 py-3 text-right text-gray-300">
                      {result.win_rate?.toFixed(2) || '-'}%
                    </td>
                    <td className="px-4 py-3 text-right text-gray-300">
                      {result.sharpe_ratio?.toFixed(2) || '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

// 自选管理组件
function Watchlist() {
  const [groups, setGroups] = useState<WatchlistGroup[]>([]);
  const [selectedGroup, setSelectedGroup] = useState<number | null>(null);
  const [stocks, setStocks] = useState<any[]>([]);
  const [newGroupName, setNewGroupName] = useState('');
  const [showAddStock, setShowAddStock] = useState(false);
  const [stockCode, setStockCode] = useState('');

  useEffect(() => {
    fetchGroups();
  }, []);

  useEffect(() => {
    if (selectedGroup) {
      fetchStocks(selectedGroup);
    }
  }, [selectedGroup]);

  const fetchGroups = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/watchlist/groups`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setGroups(data);
        if (data.length > 0 && !selectedGroup) {
          setSelectedGroup(data[0].id);
        }
      }
    } catch (error) {
      console.error('获取分组失败:', error);
    }
  };

  const fetchStocks = async (groupId: number) => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/watchlist/stocks/${groupId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setStocks(data);
      }
    } catch (error) {
      console.error('获取自选股失败:', error);
    }
  };

  const handleCreateGroup = async () => {
    if (!newGroupName) return;

    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/watchlist/groups`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ name: newGroupName })
      });

      if (res.ok) {
        toast.success('分组创建成功');
        setNewGroupName('');
        fetchGroups();
      }
    } catch (error) {
      console.error('创建分组失败:', error);
    }
  };

  const handleDeleteGroup = async (groupId: number) => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/watchlist/groups/${groupId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (res.ok) {
        toast.success('分组删除成功');
        if (selectedGroup === groupId) {
          setSelectedGroup(null);
        }
        fetchGroups();
      }
    } catch (error) {
      console.error('删除分组失败:', error);
    }
  };

  const handleAddStock = async () => {
    if (!selectedGroup || !stockCode) return;

    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/watchlist/stocks`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          group_id: selectedGroup,
          code: stockCode
        })
      });

      if (res.ok) {
        toast.success('添加成功');
        setStockCode('');
        setShowAddStock(false);
        fetchStocks(selectedGroup);
      } else {
        const data = await res.json();
        toast.error(data.error || '添加失败');
      }
    } catch (error) {
      console.error('添加自选股失败:', error);
    }
  };

  const handleRemoveStock = async (stockId: number) => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/watchlist/stocks/${stockId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (res.ok && selectedGroup) {
        toast.success('删除成功');
        fetchStocks(selectedGroup);
      }
    } catch (error) {
      console.error('删除自选股失败:', error);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white">自选管理</h2>

      {/* 分组管理 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">分组管理</h3>

        <div className="flex flex-wrap gap-2 mb-4">
          {groups.map(group => (
            <div
              key={group.id}
              onClick={() => setSelectedGroup(group.id)}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg cursor-pointer transition-colors ${
                selectedGroup === group.id
                  ? 'bg-[#2962FF] text-white'
                  : 'bg-[#252525] text-gray-300 hover:bg-[#3D3D3D]'
              }`}
            >
              <span>{group.name}</span>
              <span className="text-xs opacity-70">({group.stocks_count})</span>
              <button
                onClick={(e) => { e.stopPropagation(); handleDeleteGroup(group.id); }}
                className="ml-2 text-red-400 hover:text-red-300"
              >
                <Trash2 className="w-3 h-3" />
              </button>
            </div>
          ))}
        </div>

        <div className="flex gap-2">
          <input
            type="text"
            value={newGroupName}
            onChange={e => setNewGroupName(e.target.value)}
            placeholder="新分组名称"
            className="flex-1 px-4 py-2 bg-[#252525] border border-[#2D2D2D] rounded-lg text-white"
          />
          <button
            onClick={handleCreateGroup}
            className="px-4 py-2 bg-[#2962FF] text-white rounded-lg hover:bg-[#1976D2]"
          >
            创建分组
          </button>
        </div>
      </div>

      {/* 自选股列表 */}
      {selectedGroup && (
        <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-white">自选股</h3>
            <button
              onClick={() => setShowAddStock(!showAddStock)}
              className="flex items-center gap-2 px-3 py-1.5 bg-[#2962FF] text-white rounded-lg text-sm"
            >
              <Plus className="w-4 h-4" />
              添加股票
            </button>
          </div>

          {showAddStock && (
            <div className="flex gap-2 mb-4">
              <input
                type="text"
                value={stockCode}
                onChange={e => setStockCode(e.target.value)}
                placeholder="输入股票代码"
                className="flex-1 px-4 py-2 bg-[#252525] border border-[#2D2D2D] rounded-lg text-white"
              />
              <button
                onClick={handleAddStock}
                className="px-4 py-2 bg-[#2962FF] text-white rounded-lg"
              >
                添加
              </button>
            </div>
          )}

          {stocks.length === 0 ? (
            <p className="text-gray-400 text-center py-8">暂无自选股</p>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {stocks.map(stock => (
                <div key={stock.id} className="flex items-center justify-between p-4 bg-[#252525] rounded-lg">
                  <div>
                    <p className="text-white font-medium">{stock.code}</p>
                    <p className="text-gray-400 text-sm">{stock.name}</p>
                    <p className={`text-lg font-bold mt-1 ${stock.change_pct >= 0 ? 'text-[#F63538]' : 'text-[#30CC5A]'}`}>
                      {stock.price?.toFixed(2) || '-'}
                      <span className="text-sm ml-2">
                        {stock.change_pct >= 0 ? '+' : ''}{stock.change_pct?.toFixed(2) || '0.00'}%
                      </span>
                    </p>
                  </div>
                  <button
                    onClick={() => handleRemoveStock(stock.id)}
                    className="p-2 text-red-500 hover:bg-red-500/10 rounded-lg"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// 告警中心组件
function Alerts() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [showCreate, setShowCreate] = useState(false);
  const [newAlert, setNewAlert] = useState({ stock_code: '', alert_type: 'price', condition: {} });

  useEffect(() => {
    fetchAlerts();
    fetchLogs();
  }, []);

  const fetchAlerts = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/alerts`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAlerts(data);
      }
    } catch (error) {
      console.error('获取告警失败:', error);
    }
  };

  const fetchLogs = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/alerts/logs`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setLogs(data);
      }
    } catch (error) {
      console.error('获取告警日志失败:', error);
    }
  };

  const handleCreateAlert = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/alerts`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(newAlert)
      });

      if (res.ok) {
        toast.success('告警创建成功');
        setShowCreate(false);
        setNewAlert({ stock_code: '', alert_type: 'price', condition: {} });
        fetchAlerts();
      }
    } catch (error) {
      console.error('创建告警失败:', error);
    }
  };

  const handleDeleteAlert = async (id: number) => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${API_BASE}/alerts/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (res.ok) {
        toast.success('告警删除成功');
        fetchAlerts();
      }
    } catch (error) {
      console.error('删除告警失败:', error);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white">告警中心</h2>

      {/* 告警配置 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-white">告警配置</h3>
          <button
            onClick={() => setShowCreate(!showCreate)}
            className="flex items-center gap-2 px-3 py-1.5 bg-[#2962FF] text-white rounded-lg text-sm"
          >
            <Plus className="w-4 h-4" />
            创建告警
          </button>
        </div>

        {showCreate && (
          <div className="mb-4 p-4 bg-[#252525] rounded-lg space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm text-gray-400 mb-2">股票代码</label>
                <input
                  type="text"
                  value={newAlert.stock_code}
                  onChange={e => setNewAlert(prev => ({ ...prev, stock_code: e.target.value }))}
                  placeholder="空表示全部股票"
                  className="w-full px-4 py-2 bg-[#1E1E1E] border border-[#2D2D2D] rounded-lg text-white"
                />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-2">告警类型</label>
                <select
                  value={newAlert.alert_type}
                  onChange={e => setNewAlert(prev => ({ ...prev, alert_type: e.target.value }))}
                  className="w-full px-4 py-2 bg-[#1E1E1E] border border-[#2D2D2D] rounded-lg text-white"
                >
                  <option value="price">价格告警</option>
                  <option value="indicator">技术指标告警</option>
                  <option value="volume">成交量告警</option>
                </select>
              </div>
            </div>
            <button
              onClick={handleCreateAlert}
              className="w-full px-4 py-2 bg-[#2962FF] text-white rounded-lg"
            >
              保存告警
            </button>
          </div>
        )}

        {alerts.length === 0 ? (
          <p className="text-gray-400 text-center py-8">暂无告警配置</p>
        ) : (
          <div className="space-y-2">
            {alerts.map(alert => (
              <div key={alert.id} className="flex items-center justify-between p-4 bg-[#252525] rounded-lg">
                <div>
                  <p className="text-white">
                    {alert.stock_code || '全部股票'}
                    <span className="text-gray-400 ml-2">- {alert.alert_type}</span>
                  </p>
                  <p className="text-gray-500 text-sm">
                    {alert.is_active ? '启用' : '禁用'}
                  </p>
                </div>
                <button
                  onClick={() => handleDeleteAlert(alert.id)}
                  className="p-2 text-red-500 hover:bg-red-500/10 rounded-lg"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 告警日志 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">告警历史</h3>

        {logs.length === 0 ? (
          <p className="text-gray-400 text-center py-8">暂无告警记录</p>
        ) : (
          <div className="space-y-2">
            {logs.map(log => (
              <div key={log.id} className={`p-4 rounded-lg ${log.is_read ? 'bg-[#252525]' : 'bg-[#2962FF]/10 border border-[#2962FF]/30'}`}>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-white">
                      <span className="font-medium">{log.stock_name}</span>
                      <span className="text-gray-400 ml-2">({log.stock_code})</span>
                    </p>
                    <p className="text-gray-400 text-sm mt-1">{log.condition}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-white font-mono">¥{log.trigger_price?.toFixed(2)}</p>
                    <p className="text-gray-500 text-xs mt-1">
                      <Clock className="w-3 h-3 inline mr-1" />
                      {new Date(log.trigger_time).toLocaleString()}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

// 设置组件
function Settings() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [isLoggedIn, setIsLoggedIn] = useState(!!localStorage.getItem('token'));

  const handleLogin = async () => {
    try {
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });

      if (res.ok) {
        const data = await res.json();
        localStorage.setItem('token', data.access_token);
        setIsLoggedIn(true);
        toast.success('登录成功');
      } else {
        toast.error('登录失败');
      }
    } catch (error) {
      console.error('登录失败:', error);
      toast.error('登录失败');
    }
  };

  const handleRegister = async () => {
    try {
      const res = await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password, email: `${username}@example.com` })
      });

      if (res.ok) {
        const data = await res.json();
        localStorage.setItem('token', data.access_token);
        setIsLoggedIn(true);
        toast.success('注册成功');
      } else {
        toast.error('注册失败');
      }
    } catch (error) {
      console.error('注册失败:', error);
      toast.error('注册失败');
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsLoggedIn(false);
    toast.success('已退出登录');
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold text-white">设置</h2>

      {/* 用户认证 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">用户认证</h3>

        {isLoggedIn ? (
          <div className="flex items-center justify-between">
            <p className="text-green-400">已登录</p>
            <button
              onClick={handleLogout}
              className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600"
            >
              退出登录
            </button>
          </div>
        ) : (
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-2">用户名</label>
              <input
                type="text"
                value={username}
                onChange={e => setUsername(e.target.value)}
                className="w-full px-4 py-2 bg-[#252525] border border-[#2D2D2D] rounded-lg text-white"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-2">密码</label>
              <input
                type="password"
                value={password}
                onChange={e => setPassword(e.target.value)}
                className="w-full px-4 py-2 bg-[#252525] border border-[#2D2D2D] rounded-lg text-white"
              />
            </div>
            <div className="flex gap-3">
              <button
                onClick={handleLogin}
                className="px-4 py-2 bg-[#2962FF] text-white rounded-lg hover:bg-[#1976D2]"
              >
                登录
              </button>
              <button
                onClick={handleRegister}
                className="px-4 py-2 bg-[#2D2D2D] text-gray-300 rounded-lg hover:bg-[#3D3D3D]"
              >
                注册
              </button>
            </div>
          </div>
        )}
      </div>

      {/* 关于 */}
      <div className="bg-[#1E1E1E] rounded-xl p-4 border border-[#2D2D2D]">
        <h3 className="text-lg font-semibold text-white mb-4">关于</h3>
        <div className="space-y-2 text-gray-400">
          <p>QuantPick 个人量化选股终端</p>
          <p>版本: 1.0.0</p>
          <p>数据来源: AkShare</p>
        </div>
      </div>
    </div>
  );
}

// 移动端顶部导航
function MobileNav({ onMenuClick }: { onMenuClick: () => void }) {
  return (
    <div className="lg:hidden fixed top-0 left-0 right-0 h-16 bg-[#1E1E1E] border-b border-[#2D2D2D] z-30 flex items-center justify-between px-4">
      <button onClick={onMenuClick} className="p-2 text-gray-300">
        <Menu className="w-6 h-6" />
      </button>
      <h1 className="text-xl font-bold text-[#2962FF]">宽匠量化</h1>
      <div className="w-10" />
    </div>
  );
}

// 主应用
function AppContent() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const location = useLocation();

  return (
    <div className="min-h-screen bg-[#121212]">
      <MobileNav onMenuClick={() => setSidebarOpen(true)} />
      <Sidebar isOpen={sidebarOpen} setIsOpen={setSidebarOpen} />

      <main className="lg:ml-60 pt-16 lg:pt-0">
        <div className="p-4 lg:p-8">
          <div className="max-w-7xl mx-auto">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/screener" element={<Screener />} />
              <Route path="/strategy" element={<StrategyBuilder />} />
              <Route path="/backtest" element={<Backtest />} />
              <Route path="/watchlist" element={<Watchlist />} />
              <Route path="/alerts" element={<Alerts />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </div>
        </div>
      </main>

      <Toaster
        position="top-right"
        theme="dark"
        toastOptions={{
          style: {
            background: '#1E1E1E',
            color: '#E0E0E0',
            border: '1px solid #2D2D2D'
          }
        }}
      />
    </div>
  );
}

// 根组件
export default function App() {
  return (
    <BrowserRouter>
      <AppContent />
    </BrowserRouter>
  );
}
