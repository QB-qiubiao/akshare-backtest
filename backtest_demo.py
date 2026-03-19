import akshare as ak
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# 定义股票池：主板，排除ST
symbol_list = ak.stock_info_a_code_name()
symbol_list = symbol_list[symbol_list['code'].str.startswith(('60', '00'))]
symbol_list = symbol_list[~symbol_list['name'].str.contains('ST')]
symbols = symbol_list['code'].tolist()

# 回测时间范围
start_date = '20240101'
end_date = '20260131'

# 存储结果
equity_curve = {}

for symbol in symbols[:10]:  # 为演示，仅测试前10只股票
    try:
        print(f'正在回测: {symbol}')
        # 获取日线数据
        df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust="qfq")
        df.set_index('日期', inplace=True)
        
        # 计算5日均线
        df['ma5'] = df['收盘'].rolling(5).mean()
        
        # 筛选条件
        # 1. 股价5-20元
        df = df[(df['收盘'] >= 5) & (df['收盘'] <= 20)]
        # 2. 流通市值50-300亿 (此处用成交额近似替代，需更精确数据源)
        # 3. 量比 > 1.8, 换手率3%-8%
        # 4. 5日均线向上，股价站上5日线
        df['ma5_up'] = df['ma5'].diff() > 0
        df['price_above_ma5'] = df['收盘'] > df['ma5']
        
        # 生成买入信号 (简化)
        df['signal'] = df['ma5_up'] & df['price_above_ma5']
        
        # 计算净值 (简化算术累加)
        df['return'] = df['收盘'].pct_change().fillna(0)
        df['strategy_return'] = df['return'] * df['signal'].shift(1).fillna(0)
        df['cum_return'] = (1 + df['strategy_return']).cumprod()
        
        equity_curve[symbol] = df['cum_return']
    
    except Exception as e:
        print(f'{symbol} 回测失败: {e}')

# 绘制净值曲线
plt.figure(figsize=(12, 6))
for symbol, curve in equity_curve.items():
    plt.plot(curve.index, curve.values, label=symbol)
plt.title('AKShare 简化回测净值曲线 (2024-01-01 至 2026-01-31)')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('equity_curve.png')
print('回测完成，结果已保存。')