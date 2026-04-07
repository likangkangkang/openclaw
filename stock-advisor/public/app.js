// 每日操盘助手 - 前端逻辑

let currentTab = 'recommendation';
let portfolioData = null;

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    loadRecommendation();
    loadPortfolio();
});

// 切换标签页
function switchTab(tab) {
    currentTab = tab;
    
    // 更新标签样式
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelector(`[onclick="switchTab('${tab}')"]`).classList.add('active');
    
    // 更新内容显示
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
    document.getElementById(tab).classList.add('active');
    
    // 加载对应数据
    if (tab === 'recommendation') {
        loadRecommendation();
    } else if (tab === 'holdings') {
        loadHoldings();
    } else if (tab === 'history') {
        loadHistory();
    }
}

// 加载今日推荐
async function loadRecommendation() {
    const stockList = document.getElementById('stockList');
    stockList.innerHTML = '<div class="loading">正在分析市场...</div>';
    
    try {
        const response = await fetch('/api/recommendation');
        const result = await response.json();
        
        if (result.success) {
            const { action, type, reason, stocks } = result.data;
            
            document.getElementById('todayAction').textContent = action;
            document.getElementById('todayAction').className = `action-badge action-${type}`;
            document.getElementById('actionReason').textContent = reason;
            
            if (stocks && stocks.length > 0) {
                displayStocks(stocks);
            } else {
                stockList.innerHTML = '<div class="loading">今日无推荐操作</div>';
            }
        } else {
            stockList.innerHTML = '<div class="loading">加载失败，请刷新重试</div>';
        }
    } catch (error) {
        console.error('加载推荐失败:', error);
        stockList.innerHTML = '<div class="loading">网络错误，请检查连接</div>';
    }
}

// 显示股票列表
function displayStocks(stocks) {
    const stockList = document.getElementById('stockList');
    
    stockList.innerHTML = stocks.map(stock => `
        <div class="stock-item">
            <div class="stock-info">
                <div class="stock-code">${stock.code}</div>
                <div class="stock-name">${stock.name}</div>
                <div class="stock-reason">💡 ${stock.reason}</div>
            </div>
            <div class="stock-action">
                <div class="stock-price">¥${stock.price.toFixed(2)}</div>
                <div class="stock-change ${stock.change >= 0 ? 'profit-positive' : 'profit-negative'}">
                    ${stock.change >= 0 ? '+' : ''}${stock.change.toFixed(2)}%
                </div>
                <div class="stock-position">${stock.position}</div>
            </div>
        </div>
    `).join('');
}

// 加载持仓信息
async function loadPortfolio() {
    try {
        const response = await fetch('/api/portfolio');
        const result = await response.json();
        
        if (result.success) {
            portfolioData = result.data;
            updateStats();
        }
    } catch (error) {
        console.error('加载持仓失败:', error);
    }
}

// 更新统计数据
function updateStats() {
    if (!portfolioData) return;
    
    const { currentReturn, currentCapital, startDate } = portfolioData;
    
    // 更新收益率
    const returnElement = document.getElementById('totalReturn');
    returnElement.textContent = (currentReturn >= 0 ? '+' : '') + currentReturn.toFixed(2) + '%';
    returnElement.className = 'stat-value ' + (currentReturn >= 0 ? 'profit-positive' : 'profit-negative');
    
    // 更新总资产
    document.getElementById('totalAssets').textContent = '¥' + currentCapital.toLocaleString('zh-CN', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    });
    
    // 计算剩余天数
    const start = new Date(startDate);
    const today = new Date();
    const daysPassed = Math.floor((today - start) / (1000 * 60 * 60 * 24));
    const daysLeft = 90 - daysPassed;
    document.getElementById('daysLeft').textContent = daysLeft + '天';
}

// 加载持仓列表
async function loadHoldings() {
    const holdingsList = document.getElementById('holdingsList');
    holdingsList.innerHTML = '<div class="loading">正在加载持仓...</div>';
    
    try {
        const response = await fetch('/api/portfolio');
        const result = await response.json();
        
        if (result.success) {
            const { holdings, cash } = result.data;
            
            if (holdings.length === 0) {
                holdingsList.innerHTML = '<div class="loading">暂无持仓</div>';
                return;
            }
            
            let html = holdings.map(holding => {
                const profitClass = holding.profitPercent >= 0 ? 'profit-positive' : 'profit-negative';
                const profitSign = holding.profitPercent >= 0 ? '+' : '';
                
                return `
                    <div class="holding-item">
                        <div class="holding-header">
                            <div>
                                <div class="stock-code">${holding.code}</div>
                                <div class="stock-name">${holding.name}</div>
                            </div>
                            <div style="text-align: right;">
                                <div class="stock-price">¥${holding.currentPrice?.toFixed(2) || '-'}</div>
                                <div class="${profitClass}">
                                    ${profitSign}${holding.profitPercent?.toFixed(2) || '0.00'}%
                                </div>
                            </div>
                        </div>
                        <div class="holding-details">
                            <div>持仓: ${holding.shares}股</div>
                            <div>成本: ¥${holding.avgPrice.toFixed(2)}</div>
                            <div>市值: ¥${holding.currentValue?.toFixed(0) || '-'}</div>
                            <div class="${profitClass}">
                                盈亏: ${profitSign}¥${holding.profit?.toFixed(0) || '0'}
                            </div>
                        </div>
                    </div>
                `;
            }).join('');
            
            html += `
                <div class="holding-item" style="background: #f9fafb;">
                    <div class="holding-header">
                        <div class="stock-name">可用现金</div>
                        <div class="stock-price">¥${cash.toLocaleString('zh-CN', {
                            minimumFractionDigits: 0,
                            maximumFractionDigits: 0
                        })}</div>
                    </div>
                </div>
            `;
            
            holdingsList.innerHTML = html;
        } else {
            holdingsList.innerHTML = '<div class="loading">加载失败</div>';
        }
    } catch (error) {
        console.error('加载持仓失败:', error);
        holdingsList.innerHTML = '<div class="loading">网络错误</div>';
    }
}

// 加载交易记录
async function loadHistory() {
    const historyList = document.getElementById('historyList');
    historyList.innerHTML = '<div class="loading">正在加载记录...</div>';
    
    try {
        const response = await fetch('/api/history');
        const result = await response.json();
        
        if (result.success) {
            const history = result.data;
            
            if (history.length === 0) {
                historyList.innerHTML = '<div class="loading">暂无交易记录</div>';
                return;
            }
            
            const html = history.map(record => {
                const isBuy = record.type === 'buy';
                const date = new Date(record.date).toLocaleDateString('zh-CN');
                
                let detailHtml = `
                    <div class="holding-item">
                        <div class="holding-header">
                            <div>
                                <span class="action-badge ${isBuy ? 'action-buy' : 'action-sell'}">
                                    ${isBuy ? '买入' : '卖出'}
                                </span>
                                <span class="stock-code" style="margin-left: 8px;">${record.code}</span>
                            </div>
                            <div style="text-align: right;">
                                <div class="stock-price">¥${record.price.toFixed(2)}</div>
                            </div>
                        </div>
                        <div class="holding-details">
                            <div>数量: ${record.shares}股</div>
                            <div>金额: ¥${(isBuy ? record.cost : record.revenue).toFixed(0)}</div>
                            <div>日期: ${date}</div>
                `;
                
                if (!isBuy && record.profit !== undefined) {
                    const profitClass = record.profit >= 0 ? 'profit-positive' : 'profit-negative';
                    const profitSign = record.profit >= 0 ? '+' : '';
                    detailHtml += `
                        <div class="${profitClass}">
                            盈亏: ${profitSign}¥${record.profit.toFixed(0)} (${profitSign}${record.profitPercent.toFixed(2)}%)
                        </div>
                    `;
                } else {
                    detailHtml += '<div></div>';
                }
                
                detailHtml += `
                        </div>
                    </div>
                `;
                
                return detailHtml;
            }).join('');
            
            historyList.innerHTML = html;
        } else {
            historyList.innerHTML = '<div class="loading">加载失败</div>';
        }
    } catch (error) {
        console.error('加载记录失败:', error);
        historyList.innerHTML = '<div class="loading">网络错误</div>';
    }
}

// 刷新所有数据
async function refreshAll() {
    const btn = document.querySelector('.refresh-btn');
    btn.textContent = '🔄 刷新中...';
    btn.disabled = true;
    
    await Promise.all([
        loadRecommendation(),
        loadPortfolio()
    ]);
    
    if (currentTab === 'holdings') {
        await loadHoldings();
    } else if (currentTab === 'history') {
        await loadHistory();
    }
    
    btn.textContent = '🔄 刷新';
    btn.disabled = false;
}
