# AI-Quant: 中芯国际 A/H 股行情分析

基于 Tushare 和腾讯财经 API 获取中芯国际 A股(688981.SH)和港股(00981.HK)近一年日线行情数据，使用 ECharts 构建可视化看板。

## 项目内容

### 数据文件
- `smic_688981_daily.csv/json` — A股日线数据 (Tushare)
- `smic_0981_hk_daily.csv/json` — H股日线数据 (腾讯财经)

### 可视化看板
- `smic_kline_panel.html` — A股 K线+成交量面板
- `smic_ah_comparison.html` — A/H 股对比分析看板

### 数据采集脚本
- `fetch_data.py` — 获取 A股数据
- `fetch_hk_data.py` — 获取 H股数据

## 技术栈
- Python 3 (urllib + json)
- ECharts 5.5
- Tushare REST API
- 腾讯财经 API

## 在线浏览
- GitHub Pages: https://zx18982.github.io/ai-quant/
