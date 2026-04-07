const express = require('express');
const axios = require('axios');
const fs = require('fs').promises;
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3001;

// 中间件
app.use(express.json());
app.use(express.static('public'));

// 数据文件路径
const DATA_DIR = path.join(__dirname, 'data');
const PORTFOLIO_FILE = path.join(DATA_DIR, 'portfolio.json');
const HISTORY_FILE = path.join(DATA_DIR, 'history.json');

// 确保数据目录存在
async function ensureDataDir() {
    try {
        await fs.mkdir(DATA_DIR, { recursive: true });
    } catch (error) {
        console.error('创建数据目录失败:', error);
    }
}

// 初始化数据文件
async function initDataFiles() {
    await ensureDataDir();
    
    try {
        await fs.access(PORTFOLIO_FILE);
    } catch {
        const initialPortfolio = {
            startDate: new Date().toISOString().split('T')[0],
            initialCapital: 100000,
            currentCapital: 100000,
            currentReturn: 0,
            holdings: [],
            cash: 100000
        };
        await fs.writeFile(PORTFOLIO_FILE, JSON.stringify(initialPortfolio, null, 2));
    }
    
    try {
        await fs.access(HISTORY_FILE);
    } catch {
        await fs.writeFile(HISTORY_FILE, JSON.stringify([], null, 2));
    }
}

// 获取股票实时数据
async function fetchStockData(code) {
    try {
        const secid = code.startsWith('6') ? `1.${code}` : `0.${code}`;
        const url = `http://push2.eastmoney.com/api/qt/stock/get?secid=${secid}&fields=f43,f44,f45,f46,f47,f48,f49,f50,f51,f52,f57,f58,f60,f107,f152,f162,f169,f170,f171`;
        
        const response = await axios.get(url, { timeout: 5000 });
        const data = response.data;
        
        if (data.data) {
            const d = data.data;
            return {
                code: code,
                name: d.f58,
                price: d.f43 / 100,
                change: d.f170 / 100,
                changePercent: d.f169 / 100,
                volume: d.f47,
                amount: d.f48,
                high: d.f44 / 100,
                low: d.f45 / 100,
                open: d.f46 / 100,
                preClose: d.f60 / 100
            };
        }
        return null;
    } catch (error) {
        console.error(`获取股票 ${code} 数据失败:`, error.message);
        return null;
    }
}

// 智能选股算法
async function selectStocks() {
    // 股票池：防御型 + 价值型
    const stockPool = [
        '600036', // 招商银行
        '600900', // 长江电力
        '601318', // 中国平安
        '600519', // 贵州茅台
        '601166', // 兴业银行
        '600887', // 伊利股份
        '000858', // 五粮液
        '601288', // 农业银行
        '600030', // 中信证券
        '601398'  // 工商银行
    ];
    
    const stocksData = [];
    
    for (const code of stockPool) {
        const data = await fetchStockData(code);
        if (data) {
            stocksData.push(data);
        }
        // 避免请求过快
        await new Promise(resolve => setTimeout(resolve, 200));
    }
    
    // 选股逻辑：
    // 1. 跌幅较大（-3% ~ -1%）- 低吸机会
    // 2. 价格相对低位
    // 3. 成交量适中
    const candidates = stocksData
        .filter(s => s.changePercent < -1 && s.changePercent > -5)
        .sort((a, b) => a.changePercent - b.changePercent)
        .slice(0, 3);
    
    return candidates.map(stock => ({
        code: stock.code,
        name: stock.name,
        price: stock.price,
        change: stock.changePercent,
        position: '建议仓位 25%',
        reason: `当前跌幅${stock.changePercent.toFixed(2)}%，低吸机会`
    }));
}

// API: 获取今日推荐
app.get('/api/recommendation', async (req, res) => {
    try {
        const stocks = await selectStocks();
        
        let action, reason, type;
        
        if (stocks.length >= 3) {
            action = '买入';
            type = 'buy';
            reason = `市场调整，精选${stocks.length}只低位潜力股`;
        } else if (stocks.length > 0) {
            action = '持仓观望';
            type = 'hold';
            reason = '市场震荡，暂不操作，等待明确信号';
        } else {
            action = '持仓观望';
            type = 'hold';
            reason = '市场平稳，继续持有现有仓位';
        }
        
        res.json({
            success: true,
            data: {
                action,
                type,
                reason,
                stocks,
                timestamp: new Date().toISOString()
            }
        });
    } catch (error) {
        console.error('获取推荐失败:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// API: 获取持仓信息
app.get('/api/portfolio', async (req, res) => {
    try {
        const data = await fs.readFile(PORTFOLIO_FILE, 'utf8');
        const portfolio = JSON.parse(data);
        
        // 更新持仓市值
        for (const holding of portfolio.holdings) {
            const stockData = await fetchStockData(holding.code);
            if (stockData) {
                holding.currentPrice = stockData.price;
                holding.currentValue = holding.shares * stockData.price;
                holding.profit = holding.currentValue - holding.cost;
                holding.profitPercent = (holding.profit / holding.cost) * 100;
            }
        }
        
        // 计算总资产
        const holdingsValue = portfolio.holdings.reduce((sum, h) => sum + (h.currentValue || 0), 0);
        portfolio.currentCapital = portfolio.cash + holdingsValue;
        portfolio.currentReturn = ((portfolio.currentCapital - portfolio.initialCapital) / portfolio.initialCapital) * 100;
        
        // 保存更新后的数据
        await fs.writeFile(PORTFOLIO_FILE, JSON.stringify(portfolio, null, 2));
        
        res.json({
            success: true,
            data: portfolio
        });
    } catch (error) {
        console.error('获取持仓失败:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// API: 买入股票
app.post('/api/buy', async (req, res) => {
    try {
        const { code, shares, price } = req.body;
        
        const data = await fs.readFile(PORTFOLIO_FILE, 'utf8');
        const portfolio = JSON.parse(data);
        
        const cost = shares * price;
        
        if (cost > portfolio.cash) {
            return res.status(400).json({
                success: false,
                error: '现金不足'
            });
        }
        
        // 查找是否已持有
        const existingIndex = portfolio.holdings.findIndex(h => h.code === code);
        
        if (existingIndex >= 0) {
            // 加仓
            const holding = portfolio.holdings[existingIndex];
            const totalCost = holding.cost + cost;
            const totalShares = holding.shares + shares;
            holding.avgPrice = totalCost / totalShares;
            holding.shares = totalShares;
            holding.cost = totalCost;
        } else {
            // 新建仓位
            const stockData = await fetchStockData(code);
            portfolio.holdings.push({
                code,
                name: stockData?.name || code,
                shares,
                avgPrice: price,
                cost,
                buyDate: new Date().toISOString().split('T')[0]
            });
        }
        
        portfolio.cash -= cost;
        
        await fs.writeFile(PORTFOLIO_FILE, JSON.stringify(portfolio, null, 2));
        
        // 记录历史
        const history = JSON.parse(await fs.readFile(HISTORY_FILE, 'utf8'));
        history.push({
            type: 'buy',
            code,
            shares,
            price,
            cost,
            date: new Date().toISOString()
        });
        await fs.writeFile(HISTORY_FILE, JSON.stringify(history, null, 2));
        
        res.json({
            success: true,
            data: portfolio
        });
    } catch (error) {
        console.error('买入失败:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// API: 卖出股票
app.post('/api/sell', async (req, res) => {
    try {
        const { code, shares, price } = req.body;
        
        const data = await fs.readFile(PORTFOLIO_FILE, 'utf8');
        const portfolio = JSON.parse(data);
        
        const holdingIndex = portfolio.holdings.findIndex(h => h.code === code);
        
        if (holdingIndex < 0) {
            return res.status(400).json({
                success: false,
                error: '未持有该股票'
            });
        }
        
        const holding = portfolio.holdings[holdingIndex];
        
        if (shares > holding.shares) {
            return res.status(400).json({
                success: false,
                error: '卖出数量超过持仓'
            });
        }
        
        const revenue = shares * price;
        const costBasis = (holding.cost / holding.shares) * shares;
        const profit = revenue - costBasis;
        
        if (shares === holding.shares) {
            // 清仓
            portfolio.holdings.splice(holdingIndex, 1);
        } else {
            // 减仓
            holding.shares -= shares;
            holding.cost -= costBasis;
        }
        
        portfolio.cash += revenue;
        
        await fs.writeFile(PORTFOLIO_FILE, JSON.stringify(portfolio, null, 2));
        
        // 记录历史
        const history = JSON.parse(await fs.readFile(HISTORY_FILE, 'utf8'));
        history.push({
            type: 'sell',
            code,
            shares,
            price,
            revenue,
            profit,
            profitPercent: (profit / costBasis) * 100,
            date: new Date().toISOString()
        });
        await fs.writeFile(HISTORY_FILE, JSON.stringify(history, null, 2));
        
        res.json({
            success: true,
            data: portfolio,
            profit
        });
    } catch (error) {
        console.error('卖出失败:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// API: 获取历史记录
app.get('/api/history', async (req, res) => {
    try {
        const data = await fs.readFile(HISTORY_FILE, 'utf8');
        const history = JSON.parse(data);
        
        res.json({
            success: true,
            data: history.reverse().slice(0, 50) // 最近50条
        });
    } catch (error) {
        console.error('获取历史失败:', error);
        res.status(500).json({
            success: false,
            error: error.message
        });
    }
});

// 启动服务器
async function startServer() {
    await initDataFiles();
    
    app.listen(PORT, '0.0.0.0', () => {
        console.log(`
╔════════════════════════════════════════╗
║     每日操盘助手 - 服务已启动          ║
╠════════════════════════════════════════╣
║  本地访问: http://localhost:${PORT}      ║
║  局域网访问: http://[你的IP]:${PORT}     ║
╠════════════════════════════════════════╣
║  目标: 3个月盈利20%                    ║
║  策略: 稳健为主，不追涨杀跌            ║
╚════════════════════════════════════════╝
        `);
    });
}

startServer().catch(console.error);
