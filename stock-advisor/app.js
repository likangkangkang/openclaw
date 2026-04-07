// 每日操盘助手 - 核心逻辑

// 配置
const CONFIG = {
    targetReturn: 0.20, // 目标收益率 20%
    targetDays: 90,     // 目标天数 90天
    stopLoss: -0.08,    // 单票止损 -8%
    totalStopLoss: -0.15, // 总仓止损 -15%
    apiBaseUrl: 'http://push2his.eastmoney.com/api/qt/stock/kline/get'
};

// 模拟数据（实际应该从后端API获取）
let portfolioData = {
    startDate: '2026-03-04',
    currentReturn: 0,
    holdings: []
};

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    loadTodayRecommendation();
    updateStats();
});

// 加载今日推荐
async function loadTodayRecommendation() {
    const stockList = document.getElementById('stockList');
    stockList.innerHTML = '<div class="loading">正在分析市场...</div>';
    
    // 模拟延迟
    await new Promise(resolve => setTimeout(resolve, 1000));
    
    // 今日推荐逻辑
    const today = new Date();
    const dayOfWeek = today.getDay();
    
    // 根据市场情况决定操作
    const marketAction = analyzeMarketSentiment();
    
    document.getElementById('todayAction').textContent = marketAction.action;
    document.getElementById('todayAction').className = `action-badge action-${marketAction.type}`;
    document.getElementById('actionReason').textContent = marketAction.reason;
    
    // 显示推荐股票
    if (marketAction.type === 'buy') {
        displayStocks(marketAction.stocks);
    } else if (marketAction.type === 'hold') {
        stockList.innerHTML = '<div class="loading">今日持仓观望，无新增操作</div>';
    } else {
        stockList.innerHTML = '<div class="loading">市场风险较大，建议减仓</div>';
    }
}

// 分析市场情绪（简化版）
function analyzeMarketSentiment() {
    // 这里应该调用真实的市场数据API
    // 现在用模拟逻辑
    
    const scenarios = [
        {
            type: 'buy',
            action: '买入',
            reason: '市场企稳反弹，精选3只低位潜力股',
            stocks: [
                {
                    code: '600036',
                    name: '招商银行',
                    price: 38.50,
                    position: '建议仓位 30%',
                    reason: '银行龙头，估值低，高股息5%+，防御性强'
                },
                {
                    code: '600900',
                    name: '长江电力',
                    price: 25.80,
                    position: '建议仓位 25%',
                    reason: '水电龙头，现金流稳定，分红率4%，抗跌'
     },
                {
                    code: '601318',
                    name: '中国平安',
                    price: 42.30,
                    position: '建议仓位 20%',
                    reason: '保险龙头，破净状态，估值修复空间大'
                }
            ]
        },
        {
            type: 'hold',
            action: '持仓观望',
            reason: '市场震荡整理，暂不操作，等待明确信号',
            stocks: []
        },
        {
            type: 'sell',
            action: '减仓',
            reason: '市场风险加大，建议减仓至50%，保留现金',
            stocks: []
        }
    ];
    
    // 简单逻辑：根据日期模拟不同场景
    const index = new Date().getDate() % 3;
    return scenarios[index];
}

// 显示股票列表
function displayStocks(stocks) {
    const stockList = document.getElementById('stockList');
    
    if (!stocks || stocks.length === 0) {
        stockList.innerHTML = '<div class="loading">暂无推荐</div>';
        return;
    }
    
    stockList.innerHTML = stocks.map(stock => `
        <div class="stock-item">
            <div class="stock-info">
                <div class="stock-code">${stock.code}</div>
                <div class="stock-name">${stock.name}</div>
                <div class="stock-reason">💡 ${stock.reason}</div>
            </div>
            <div class="stock-action">
                <div class="stock-price">¥${stock.price}</div>
                <div class="stock-position">${stock.position}</div>
            </div>
        </div>
    `).join('');
}

// 更新统计数据
function updateStats() {
    // 计算已过天数
    const startDate = new Date(portfolioData.startDate);
    const today = new Date();
    const daysPassed = Math.floor((today - startDate) / (1000 * 60 * 60 * 24));
    const daysLeft = CONFIG.targetDays - daysPassed;
    
    // 更新显示
    document.getElementById('totalReturn').textContent = 
        (portfolioData.currentReturn >= 0 ? '+' : '') + 
        (portfolioData.currentReturn * 100).toFixed(2) + '%';
    
    document.getElementById('daysLeft').textContent = daysLeft + '天';
    
    const progress = (portfolioData.currentReturn / CONFIG.targetReturn * 100).toFixed(0);
    document.getElementById('targetProgress').textContent = progress + '%';
    
    // 根据收益率改变颜色
    const returnElement = document.getElementById('totalReturn');
    if (portfolioData.currentReturn > 0) {
        returnElement.style.color = '#10b981';
    } else if (portfolioData.currentReturn < 0) {
        returnElement.style.color = '#ef4444';
    }
}

// 刷新数据
async function refreshData() {
    const btn = document.querySelector('.refresh-btn');
    btn.textContent = '🔄 刷新中...';
    btn.disabled = true;
    
    await loadTodayRecommendation();
    updateStats();
    
    btn.textContent = '🔄 刷新数据';
    btn.disabled = false;
}

// 获取真实股票数据（需要后端支持）
async function fetchStockData(code) {
    try {
        const secid = code.startsWith('6') ? `1.${code}` : `0.${code}`;
        const url = `${CONFIG.apiBaseUrl}?secid=${secid}&fields1=f1,f2,f3&fields2=f51,f52,f53,f54,f55,f56,f57,f58&klt=101&fqt=1&beg=20240101&end=20260304`;
        
        const response = await fetch(url);
         = await response.json();
        
        if (data.data && data.data.klines) {
            const klines = data.data.klines;
            const latest = klines[klines.length - 1].split(',');
            
            return {
                code: code,
                price: parseFloat(latest[2]),
                change: parseFloat(latest[8]),
                volume: parseInt(latest[5])
            };
        }
    } catch (error) {
        console.error('获取股票数据失败:', error);
        return null;
    }
}
