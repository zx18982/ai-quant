#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中芯国际 A/H 股对比分析 HTML 看板 (模板方式)"""

import json
import math

# 读取 A 股数据
with open("/Users/goodin/workbuddy/在线实习/outputs/smic_688981_daily.json", "r", encoding="utf-8") as f:
    a_records = json.load(f)

# 读取 H 股数据
with open("/Users/goodin/workbuddy/在线实习/outputs/smic_0981_hk_daily.json", "r", encoding="utf-8") as f:
    h_records = json.load(f)

HKD_CNY = 0.92

# 索引
a_by_date = {r["trade_date"]: r for r in a_records}
h_by_date = {r["trade_date"]: r for r in h_records}
common_dates = sorted(set(a_by_date.keys()) & set(h_by_date.keys()))
print(f"A股: {len(a_records)}, H股: {len(h_records)}, 共同交易日: {len(common_dates)}")

def fmt_date(d):
    return f"{d[:4]}-{d[4:6]}-{d[6:]}"

dates = [fmt_date(d) for d in common_dates]
a_dates_all = [fmt_date(r["trade_date"]) for r in a_records]
a_ohlc = [[r["open"], r["close"], r["low"], r["high"]] for r in a_records]
a_vols = [r["vol"] for r in a_records]
a_vol_colors = ["#e74c3c" if r["close"] >= r["pre_close"] else "#27ae60" for r in a_records]

h_dates_all = [fmt_date(r["trade_date"]) for r in h_records]
h_ohlc = [[r["open"], r["close"], r["low"], r["high"]] for r in h_records]
h_vols = [r["vol"] for r in h_records]
h_vol_colors = ["#e74c3c" if r["close"] >= r["pre_close"] else "#27ae60" for r in h_records]

common_a_closes = [a_by_date[d]["close"] for d in common_dates]
common_h_closes = [h_by_date[d]["close"] for d in common_dates]
common_a_vols = [a_by_date[d]["vol"] for d in common_dates]
common_h_vols = [h_by_date[d]["vol"] for d in common_dates]

# AH 溢价率
ah_premium = []
for i, d in enumerate(common_dates):
    a_price = a_by_date[d]["close"]
    h_price_cny = h_by_date[d]["close"] * HKD_CNY
    premium = (a_price / h_price_cny - 1) * 100
    ah_premium.append(round(premium, 2))

# 归一化
a_base = common_a_closes[0]
h_base = common_h_closes[0]
a_norm = [round(c / a_base * 100, 2) for c in common_a_closes]
h_norm = [round(c / h_base * 100, 2) for c in common_h_closes]

# 统计
def calc_stats(records):
    closes = [r["close"] for r in records]
    high_max = max(r["high"] for r in records)
    low_min = min(r["low"] for r in records)
    total_vol = sum(r["vol"] for r in records)
    change_pct = (closes[-1] - closes[0]) / closes[0] * 100
    daily_returns = [(closes[i] - closes[i-1]) / closes[i-1] for i in range(1, len(closes))]
    mean_ret = sum(daily_returns) / len(daily_returns)
    variance = sum((r - mean_ret)**2 for r in daily_returns) / len(daily_returns)
    volatility = math.sqrt(variance) * math.sqrt(252) * 100
    max_dd = 0
    peak = closes[0]
    for c in closes:
        if c > peak: peak = c
        dd = (peak - c) / peak * 100
        if dd > max_dd: max_dd = dd
    return {
        "first_close": closes[0], "last_close": closes[-1],
        "high_max": high_max, "low_min": low_min,
        "total_vol": total_vol, "change_pct": round(change_pct, 2),
        "volatility": round(volatility, 2), "max_drawdown": round(max_dd, 2),
        "count": len(records),
    }

a_stats = calc_stats(a_records)
h_stats = calc_stats(h_records)
ah_avg = sum(ah_premium) / len(ah_premium)
ah_max = max(ah_premium)
ah_min = min(ah_premium)
ah_last = ah_premium[-1]

# 构建 HTML (不使用 f-string, 使用模板替换)
html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>中芯国际 A/H 股对比分析</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
            background: #f0f2f5; color: #333; min-height: 100vh;
        }
        .header {
            background: linear-gradient(135deg, #1a2a3a 0%, #2c3e50 100%);
            color: #fff; padding: 28px 36px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        }
        .header h1 { font-size: 26px; font-weight: 700; margin-bottom: 6px; }
        .header .subtitle { font-size: 14px; color: #adb5bd; }
        .up { color: #e74c3c; }
        .down { color: #27ae60; }
        .dashboard {
            display: grid; grid-template-columns: 1fr 1fr;
            gap: 16px; padding: 20px 24px;
        }
        .full-width { grid-column: 1 / -1; }
        .card {
            background: #fff; border-radius: 8px; padding: 16px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }
        .card-title {
            font-size: 15px; font-weight: 600; color: #2c3e50;
            margin-bottom: 8px; padding-bottom: 8px;
            border-bottom: 2px solid #f0f0f0;
            display: flex; align-items: center; gap: 8px;
        }
        .badge { font-size: 11px; padding: 2px 8px; border-radius: 10px; font-weight: 400; }
        .badge-a { background: #e8f4fd; color: #2980b9; }
        .badge-h { background: #fef9e7; color: #d4a017; }
        .chart { width: 100%; height: 380px; }
        .stats-table { width: 100%; border-collapse: collapse; font-size: 14px; }
        .stats-table th, .stats-table td {
            padding: 12px 16px; text-align: center;
            border-bottom: 1px solid #f0f0f0;
        }
        .stats-table th { background: #f8f9fa; font-weight: 600; color: #495057; }
        .stats-table td:first-child { text-align: left; color: #6c757d; font-weight: 500; }
        .stats-table .value { font-variant-numeric: tabular-nums; font-weight: 600; }
        .ah-summary { display: flex; gap: 16px; padding: 16px 0; }
        .ah-summary-item {
            flex: 1; text-align: center; padding: 12px;
            background: #f8f9fa; border-radius: 6px;
        }
        .ah-summary-label { font-size: 12px; color: #999; margin-bottom: 4px; }
        .ah-summary-value { font-size: 20px; font-weight: 700; font-variant-numeric: tabular-nums; }
        .footer { text-align: center; padding: 20px; font-size: 12px; color: #aaa; }
        .legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 4px; }
    </style>
</head>
<body>

<div class="header">
    <h1>中芯国际 A/H 股对比分析</h1>
    <div class="subtitle">688981.SH (科创板·人民币) vs 00981.HK (港股·港币) · __DATE_RANGE__ · 汇率 HKD/CNY ≈ __RATE__</div>
</div>

<div style="padding: 20px 24px 0;">
    <div class="card">
        <div class="card-title">AH 溢价率概览 <span class="badge badge-a">A股</span> <span class="badge badge-h">H股</span></div>
        <div class="ah-summary">
            <div class="ah-summary-item">
                <div class="ah-summary-label">最新 AH 溢价率</div>
                <div class="ah-summary-value __AH_LAST_CLASS__">__AH_LAST__</div>
            </div>
            <div class="ah-summary-item">
                <div class="ah-summary-label">平均溢价率</div>
                <div class="ah-summary-value __AH_AVG_CLASS__">__AH_AVG__</div>
            </div>
            <div class="ah-summary-item">
                <div class="ah-summary-label">最高溢价率</div>
                <div class="ah-summary-value up">__AH_MAX__</div>
            </div>
            <div class="ah-summary-item">
                <div class="ah-summary-label">最低溢价率</div>
                <div class="ah-summary-value down">__AH_MIN__</div>
            </div>
            <div class="ah-summary-item">
                <div class="ah-summary-label">A股收盘 (CNY)</div>
                <div class="ah-summary-value">¥__A_LAST__</div>
            </div>
            <div class="ah-summary-item">
                <div class="ah-summary-label">H股收盘 (HKD)</div>
                <div class="ah-summary-value">HK$__H_LAST__</div>
            </div>
        </div>
    </div>
</div>

<div class="dashboard">
    <div class="card">
        <div class="card-title">
            <span class="legend-dot" style="background:#e74c3c;"></span>
            A股 K线 688981.SH
            <span class="badge badge-a">CNY</span>
        </div>
        <div id="aKline" class="chart"></div>
    </div>
    <div class="card">
        <div class="card-title">
            <span class="legend-dot" style="background:#f39c12;"></span>
            H股 K线 00981.HK
            <span class="badge badge-h">HKD</span>
        </div>
        <div id="hKline" class="chart"></div>
    </div>

    <div class="card full-width">
        <div class="card-title">归一化价格走势对比 (起始=100) <span class="badge badge-a">A股</span> <span class="badge badge-h">H股</span></div>
        <div id="normChart" class="chart"></div>
    </div>

    <div class="card full-width">
        <div class="card-title">AH 溢价率走势 <span class="badge" style="background:#e8f8f5;color:#1abc9c;">溢价率</span></div>
        <div id="premiumChart" class="chart"></div>
    </div>

    <div class="card full-width">
        <div class="card-title">成交量对比 <span class="badge badge-a">A股(手)</span> <span class="badge badge-h">H股(千股)</span></div>
        <div id="volChart" class="chart"></div>
    </div>

    <div class="card full-width">
        <div class="card-title">关键指标对比</div>
        <table class="stats-table">
            <thead>
                <tr>
                    <th style="width:25%;">指标</th>
                    <th>A股 688981.SH</th>
                    <th>H股 00981.HK</th>
                    <th>差异</th>
                </tr>
            </thead>
            <tbody>
                <tr><td>期初收盘价</td><td class="value">¥__A_FIRST__</td><td class="value">HK$__H_FIRST__</td><td class="value" style="color:#999;">—</td></tr>
                <tr><td>期末收盘价</td><td class="value">¥__A_LAST2__</td><td class="value">HK$__H_LAST2__</td><td class="value" style="color:#999;">—</td></tr>
                <tr><td>期间涨跌幅</td><td class="value __A_CHG_CLASS__">__A_CHG__</td><td class="value __H_CHG_CLASS__">__H_CHG__</td><td class="value __CHG_DIFF_CLASS__">__CHG_DIFF__</td></tr>
                <tr><td>最高价</td><td class="value up">¥__A_HIGH__</td><td class="value up">HK$__H_HIGH__</td><td class="value" style="color:#999;">—</td></tr>
                <tr><td>最低价</td><td class="value down">¥__A_LOW__</td><td class="value down">HK$__H_LOW__</td><td class="value" style="color:#999;">—</td></tr>
                <tr><td>年化波动率</td><td class="value">__A_VOL__</td><td class="value">__H_VOL__</td><td class="value">__VOL_DIFF__</td></tr>
                <tr><td>最大回撤</td><td class="value down">__A_DD__</td><td class="value down">__H_DD__</td><td class="value">__DD_DIFF__</td></tr>
                <tr><td>总成交量</td><td class="value">__A_TVOL__</td><td class="value">__H_TVOL__</td><td class="value" style="color:#999;">—</td></tr>
                <tr><td>交易日数</td><td class="value">__A_CNT__</td><td class="value">__H_CNT__</td><td class="value" style="color:#999;">—</td></tr>
            </tbody>
        </table>
    </div>
</div>

<div class="footer">
    数据来源: A股 Tushare · H股 腾讯财经 · 汇率固定 __RATE__ HKD/CNY · 生成时间: 2026-07-03 · 仅供学习参考，不构成投资建议
</div>

<script>
    var aDates = __A_DATES__;
    var aOhlc = __A_OHLC__;
    var aVols = __A_VOLS__;
    var aVolColors = __A_VOL_COLORS__;
    var hDates = __H_DATES__;
    var hOhlc = __H_OHLC__;
    var hVols = __H_VOLS__;
    var hVolColors = __H_VOL_COLORS__;
    var commonDates = __COMMON_DATES__;
    var aNorm = __A_NORM__;
    var hNorm = __H_NORM__;
    var ahPremium = __AH_PREMIUM__;
    var commonVolsA = __COMMON_A_VOLS__;
    var commonVolsH = __COMMON_H_VOLS__;
    var ahAvg = __AH_AVG_VAL__;

    function calcMA(ohlc, n) {
        var r = [];
        for (var i = 0; i < ohlc.length; i++) {
            if (i < n - 1) { r.push(null); continue; }
            var s = 0;
            for (var j = 0; j < n; j++) s += ohlc[i-j][1];
            r.push(parseFloat((s/n).toFixed(2)));
        }
        return r;
    }

    function makeKlineOption(dates, ohlc, vols, volColors, maColor) {
        return {
            animation: false,
            tooltip: {
                trigger: 'axis', axisPointer: { type: 'cross' },
                formatter: function(p) {
                    var i = p[0].dataIndex;
                    var o = ohlc[i][0], c = ohlc[i][1], l = ohlc[i][2], h = ohlc[i][3];
                    var color = c >= o ? '#e74c3c' : '#27ae60';
                    return '<div style="font-weight:600">' + p[0].axisValue + '</div>' +
                        '<div>开 <b>' + o.toFixed(2) + '</b></div>' +
                        '<div>收 <b style="color:' + color + '">' + c.toFixed(2) + '</b></div>' +
                        '<div>高 <b style="color:#e74c3c">' + h.toFixed(2) + '</b></div>' +
                        '<div>低 <b style="color:#27ae60">' + l.toFixed(2) + '</b></div>' +
                        '<div>量 <b>' + (vols[i]/10000).toFixed(1) + '万</b></div>';
                }
            },
            grid: [
                { left: '8%', right: '4%', top: '10%', height: '55%' },
                { left: '8%', right: '4%', top: '72%', height: '20%' }
            ],
            xAxis: [
                { type: 'category', data: dates, scale: true, boundaryGap: true,
                  axisLine: {lineStyle:{color:'#ccc'}}, axisLabel:{color:'#999',fontSize:10},
                  splitLine:{show:false}, axisTick:{show:false} },
                { type: 'category', gridIndex:1, data: dates, scale: true, boundaryGap: true,
                  axisLine: {lineStyle:{color:'#ccc'}}, axisLabel:{color:'#999',fontSize:10},
                  splitLine:{show:false}, axisTick:{show:false} }
            ],
            yAxis: [
                { scale: true, splitLine:{lineStyle:{color:'#f5f5f5'}},
                  axisLabel:{color:'#999',fontSize:10,formatter:function(v){return '¥'+v.toFixed(0);}} },
                { gridIndex:1, splitNumber:2, axisLabel:{color:'#999',fontSize:10} }
            ],
            dataZoom: [
                { type:'inside', xAxisIndex:[0,1], start:0, end:100 },
                { show:true, xAxisIndex:[0,1], type:'slider', top:'94%', height:18,
                  borderColor:'#eee', fillerColor:'rgba(52,152,219,0.08)',
                  handleStyle:{color:'#3498db'} }
            ],
            series: [
                { name:'K线', type:'candlestick', data: ohlc,
                  itemStyle:{ color:'#e74c3c', color0:'#27ae60', borderColor:'#e74c3c', borderColor0:'#27ae60' },
                  markLine:{ symbol:['none','none'], data:[{ type:'average', valueDim:'close',
                      label:{formatter:'均价:{c}',fontSize:10,color:'#7f8c8d'},
                      lineStyle:{color:'#7f8c8d',type:'dashed'} }] }
                },
                { name:'MA5', type:'line', data: calcMA(ohlc,5), symbol:'none',
                  lineStyle:{width:1,color:maColor} },
                { name:'MA20', type:'line', data: calcMA(ohlc,20), symbol:'none',
                  lineStyle:{width:1,color:'#9b59b6',opacity:0.7} },
                { name:'成交量', type:'bar', xAxisIndex:1, yAxisIndex:1,
                  data: vols.map(function(v,i){return {value:v, itemStyle:{color:volColors[i]}};}),
                  barWidth:'60%' }
            ]
        };
    }

    echarts.init(document.getElementById('aKline')).setOption(
        makeKlineOption(aDates, aOhlc, aVols, aVolColors, '#f39c12')
    );
    echarts.init(document.getElementById('hKline')).setOption(
        makeKlineOption(hDates, hOhlc, hVols, hVolColors, '#3498db')
    );

    // 归一化对比
    echarts.init(document.getElementById('normChart')).setOption({
        animation: false,
        tooltip: { trigger: 'axis', axisPointer: { type: 'cross' } },
        legend: { data: ['A股 688981.SH', 'H股 00981.HK'], top: '2%', textStyle:{fontSize:12} },
        grid: { left: '6%', right: '4%', top: '12%', bottom: '15%' },
        xAxis: { type: 'category', data: commonDates, boundaryGap: false,
                  axisLabel:{color:'#999',fontSize:10}, axisLine:{lineStyle:{color:'#ccc'}} },
        yAxis: { type: 'value', scale: true, splitLine:{lineStyle:{color:'#f5f5f5'}},
                  axisLabel:{color:'#999',formatter:'{value}'} },
        dataZoom: [
            { type:'inside', start:0, end:100 },
            { show:true, type:'slider', top:'90%', height:18, borderColor:'#eee',
               fillerColor:'rgba(52,152,219,0.08)', handleStyle:{color:'#3498db'} }
        ],
        series: [
            { name: 'A股 688981.SH', type: 'line', data: aNorm, symbol: 'none',
               lineStyle: { width: 2, color: '#e74c3c' },
               areaStyle: { color: 'rgba(231,76,60,0.05)' },
               markLine: { symbol:'none', data: [ { yAxis: 100, lineStyle:{color:'#bbb',type:'dashed'} } ] } },
            { name: 'H股 00981.HK', type: 'line', data: hNorm, symbol: 'none',
               lineStyle: { width: 2, color: '#f39c12' },
               areaStyle: { color: 'rgba(243,156,18,0.05)' } }
        ]
    });

    // AH 溢价率
    echarts.init(document.getElementById('premiumChart')).setOption({
        animation: false,
        tooltip: { trigger: 'axis', axisPointer: { type: 'cross' },
            formatter: function(p) {
                return '<div style="font-weight:600">' + p[0].axisValue + '</div>' +
                    '<div>AH溢价率: <b style="color:' + (p[0].value>=0?'#e74c3c':'#27ae60') + '">' + p[0].value.toFixed(2) + '%</b></div>';
            }
        },
        grid: { left: '6%', right: '4%', top: '10%', bottom: '15%' },
        xAxis: { type: 'category', data: commonDates, boundaryGap: false,
                  axisLabel:{color:'#999',fontSize:10}, axisLine:{lineStyle:{color:'#ccc'}} },
        yAxis: { type: 'value', scale: true, splitLine:{lineStyle:{color:'#f5f5f5'}},
                  axisLabel:{color:'#999',formatter:'{value}%'} },
        dataZoom: [
            { type:'inside', start:0, end:100 },
            { show:true, type:'slider', top:'90%', height:18, borderColor:'#eee',
               fillerColor:'rgba(52,152,219,0.08)', handleStyle:{color:'#3498db'} }
        ],
        series: [{
            name: 'AH溢价率', type: 'line', data: ahPremium, symbol: 'none',
            lineStyle: { width: 2, color: '#1abc9c' },
            areaStyle: {
                color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                    { offset: 0, color: 'rgba(26,188,156,0.3)' },
                    { offset: 1, color: 'rgba(26,188,156,0.02)' }
                ])
            },
            markLine: {
                symbol: 'none',
                data: [
                    { yAxis: 0, lineStyle:{color:'#999',type:'dashed'},
                       label:{formatter:'0%',fontSize:10} },
                    { yAxis: ahAvg, lineStyle:{color:'#e67e22',type:'dotted'},
                       label:{formatter:'均值 ' + ahAvg.toFixed(2) + '%',fontSize:10,color:'#e67e22'} }
                ]
            }
        }]
    });

    // 成交量对比
    echarts.init(document.getElementById('volChart')).setOption({
        animation: false,
        tooltip: { trigger: 'axis',
            formatter: function(p) {
                var html = '<div style="font-weight:600">' + p[0].axisValue + '</div>';
                p.forEach(function(item) {
                    html += '<div>' + item.seriesName + ': <b>' + (item.value/10000).toFixed(1) + '万</b></div>';
                });
                return html;
            }
        },
        legend: { data: ['A股成交量(手)', 'H股成交量(千股)'], top: '2%', textStyle:{fontSize:12} },
        grid: { left: '6%', right: '4%', top: '12%', bottom: '15%' },
        xAxis: { type: 'category', data: commonDates, boundaryGap: true,
                  axisLabel:{color:'#999',fontSize:10}, axisLine:{lineStyle:{color:'#ccc'}} },
        yAxis: { type: 'value', splitLine:{lineStyle:{color:'#f5f5f5'}},
                  axisLabel:{color:'#999',formatter:function(v){return (v/10000).toFixed(0)+'万';}} },
        dataZoom: [
            { type:'inside', start:0, end:100 },
            { show:true, type:'slider', top:'90%', height:18, borderColor:'#eee',
               fillerColor:'rgba(52,152,219,0.08)', handleStyle:{color:'#3498db'} }
        ],
        series: [
            { name: 'A股成交量(手)', type: 'bar', data: commonVolsA,
               barWidth: '40%', itemStyle: { color: 'rgba(231,76,60,0.7)' } },
            { name: 'H股成交量(千股)', type: 'bar', data: commonVolsH,
               barWidth: '40%', itemStyle: { color: 'rgba(243,156,18,0.7)' } }
        ]
    });

    window.addEventListener('resize', function() {
        document.querySelectorAll('.chart').forEach(function(el) {
            var c = echarts.getInstanceByDom(el);
            if (c) c.resize();
        });
    });
</script>

</body>
</html>"""

# 替换占位符
replacements = {
    "__DATE_RANGE__": f"{dates[0]} 至 {dates[-1]}",
    "__RATE__": str(HKD_CNY),
    "__AH_LAST__": f"{ah_last:+.2f}%",
    "__AH_LAST_CLASS__": "up" if ah_last >= 0 else "down",
    "__AH_AVG__": f"{ah_avg:+.2f}%",
    "__AH_AVG_CLASS__": "up" if ah_avg >= 0 else "down",
    "__AH_MAX__": f"{ah_max:+.2f}%",
    "__AH_MIN__": f"{ah_min:+.2f}%",
    "__A_LAST__": f"{a_stats['last_close']:.2f}",
    "__H_LAST__": f"{h_stats['last_close']:.2f}",
    "__A_FIRST__": f"{a_stats['first_close']:.2f}",
    "__H_FIRST__": f"{h_stats['first_close']:.2f}",
    "__A_LAST2__": f"{a_stats['last_close']:.2f}",
    "__H_LAST2__": f"{h_stats['last_close']:.2f}",
    "__A_CHG__": f"{a_stats['change_pct']:+.2f}%",
    "__A_CHG_CLASS__": "up" if a_stats['change_pct'] >= 0 else "down",
    "__H_CHG__": f"{h_stats['change_pct']:+.2f}%",
    "__H_CHG_CLASS__": "up" if h_stats['change_pct'] >= 0 else "down",
    "__CHG_DIFF__": f"{a_stats['change_pct'] - h_stats['change_pct']:+.2f}pp",
    "__CHG_DIFF_CLASS__": "up" if a_stats['change_pct'] > h_stats['change_pct'] else "down",
    "__A_HIGH__": f"{a_stats['high_max']:.2f}",
    "__H_HIGH__": f"{h_stats['high_max']:.2f}",
    "__A_LOW__": f"{a_stats['low_min']:.2f}",
    "__H_LOW__": f"{h_stats['low_min']:.2f}",
    "__A_VOL__": f"{a_stats['volatility']:.2f}%",
    "__H_VOL__": f"{h_stats['volatility']:.2f}%",
    "__VOL_DIFF__": f"{abs(a_stats['volatility'] - h_stats['volatility']):.2f}pp",
    "__A_DD__": f"-{a_stats['max_drawdown']:.2f}%",
    "__H_DD__": f"-{h_stats['max_drawdown']:.2f}%",
    "__DD_DIFF__": f"{abs(a_stats['max_drawdown'] - h_stats['max_drawdown']):.2f}pp",
    "__A_TVOL__": f"{a_stats['total_vol']/10000:.0f}万手",
    "__H_TVOL__": f"{h_stats['total_vol']/10000:.0f}万千股",
    "__A_CNT__": str(a_stats['count']),
    "__H_CNT__": str(h_stats['count']),
    "__A_DATES__": json.dumps(a_dates_all, ensure_ascii=False),
    "__A_OHLC__": json.dumps(a_ohlc, ensure_ascii=False),
    "__A_VOLS__": json.dumps(a_vols, ensure_ascii=False),
    "__A_VOL_COLORS__": json.dumps(a_vol_colors, ensure_ascii=False),
    "__H_DATES__": json.dumps(h_dates_all, ensure_ascii=False),
    "__H_OHLC__": json.dumps(h_ohlc, ensure_ascii=False),
    "__H_VOLS__": json.dumps(h_vols, ensure_ascii=False),
    "__H_VOL_COLORS__": json.dumps(h_vol_colors, ensure_ascii=False),
    "__COMMON_DATES__": json.dumps(dates, ensure_ascii=False),
    "__A_NORM__": json.dumps(a_norm, ensure_ascii=False),
    "__H_NORM__": json.dumps(h_norm, ensure_ascii=False),
    "__AH_PREMIUM__": json.dumps(ah_premium, ensure_ascii=False),
    "__COMMON_A_VOLS__": json.dumps(common_a_vols, ensure_ascii=False),
    "__COMMON_H_VOLS__": json.dumps(common_h_vols, ensure_ascii=False),
    "__AH_AVG_VAL__": str(round(ah_avg, 2)),
}

for key, val in replacements.items():
    html = html.replace(key, val)

output_path = "/Users/goodin/workbuddy/在线实习/outputs/smic_ah_comparison.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"HTML 对比看板已生成: {output_path}")
print(f"文件大小: {len(html)} 字符")
