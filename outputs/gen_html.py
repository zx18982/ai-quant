#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成中芯国际 K线+交易量 HTML 面板"""

import json

# 读取 JSON 数据
with open("/Users/goodin/workbuddy/在线实习/outputs/smic_688981_daily.json", "r", encoding="utf-8") as f:
    records = json.load(f)

# 转换日期格式 20250703 -> 2025-07-03
dates = []
ohlc = []
volumes = []
vol_colors = []

for r in records:
    d = r["trade_date"]
    formatted = f"{d[:4]}-{d[4:6]}-{d[6:]}"
    dates.append(formatted)

    ohlc.append([r["open"], r["close"], r["low"], r["high"]])

    vol = r["vol"]
    volumes.append(vol)

    # 中国股市: 涨红跌绿
    if r["close"] >= r["pre_close"]:
        vol_colors.append("#e74c3c")  # 红 - 涨
    else:
        vol_colors.append("#27ae60")  # 绿 - 跌

# 计算统计信息
closes = [r["close"] for r in records]
high_max = max(r["high"] for r in records)
low_min = min(r["low"] for r in records)
total_vol = sum(r["vol"] for r in records)
last_close = closes[-1]
first_close = closes[0]
change_pct = (last_close - first_close) / first_close * 100

stats = {
    "first_close": first_close,
    "last_close": last_close,
    "high_max": high_max,
    "low_min": low_min,
    "total_vol": total_vol,
    "change_pct": round(change_pct, 2),
    "data_count": len(records),
}

# 嵌入数据到 HTML
html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>中芯国际 (688981.SH) 行情面板</title>
    <script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
            background: #f0f2f5;
            color: #333;
            min-height: 100vh;
        }}
        .header {{
            background: linear-gradient(135deg, #1a2a3a 0%, #2c3e50 100%);
            color: #fff;
            padding: 24px 32px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        }}
        .header-left h1 {{
            font-size: 24px;
            font-weight: 600;
            margin-bottom: 4px;
        }}
        .header-left .subtitle {{
            font-size: 14px;
            color: #adb5bd;
        }}
        .header-right {{
            text-align: right;
        }}
        .header-right .price {{
            font-size: 36px;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
        }}
        .header-right .change {{
            font-size: 16px;
            margin-top: 4px;
            font-variant-numeric: tabular-nums;
        }}
        .up {{ color: #e74c3c; }}
        .down {{ color: #27ae60; }}

        .stats-bar {{
            display: flex;
            gap: 0;
            background: #fff;
            margin: 16px 24px 0;
            border-radius: 8px 8px 0 0;
            overflow: hidden;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }}
        .stat-item {{
            flex: 1;
            padding: 14px 20px;
            border-right: 1px solid #e8e8e8;
            text-align: center;
        }}
        .stat-item:last-child {{ border-right: none; }}
        .stat-label {{
            font-size: 12px;
            color: #999;
            margin-bottom: 6px;
        }}
        .stat-value {{
            font-size: 18px;
            font-weight: 600;
            font-variant-numeric: tabular-nums;
        }}

        .chart-container {{
            background: #fff;
            margin: 0 24px 24px;
            border-radius: 0 0 8px 8px;
            padding: 16px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }}
        #klineChart {{
            width: 100%;
            height: 520px;
        }}
        .footer {{
            text-align: center;
            padding: 16px;
            font-size: 12px;
            color: #aaa;
        }}
        .tooltip-custom {{
            font-size: 13px;
        }}
        .tooltip-custom .row {{
            display: flex;
            justify-content: space-between;
            gap: 16px;
        }}
    </style>
</head>
<body>

<div class="header">
    <div class="header-left">
        <h1>中芯国际 688981.SH</h1>
        <div class="subtitle">科创板 · 近一年日线行情 · {dates[0]} 至 {dates[-1]}</div>
    </div>
    <div class="header-right">
        <div class="price {'up' if change_pct >= 0 else 'down'}">¥{last_close:.2f}</div>
        <div class="change {'up' if change_pct >= 0 else 'down'}">
            {'▲' if change_pct >= 0 else '▼'} {change_pct:+.2f}% (一年)
        </div>
    </div>
</div>

<div class="stats-bar">
    <div class="stat-item">
        <div class="stat-label">期初收盘价</div>
        <div class="stat-value">¥{first_close:.2f}</div>
    </div>
    <div class="stat-item">
        <div class="stat-label">最高价</div>
        <div class="stat-value up">¥{high_max:.2f}</div>
    </div>
    <div class="stat-item">
        <div class="stat-label">最低价</div>
        <div class="stat-value down">¥{low_min:.2f}</div>
    </div>
    <div class="stat-item">
        <div class="stat-label">总成交量(手)</div>
        <div class="stat-value">{total_vol/10000:.1f}万</div>
    </div>
    <div class="stat-item">
        <div class="stat-label">交易日数</div>
        <div class="stat-value">{stats['data_count']}</div>
    </div>
</div>

<div class="chart-container">
    <div id="klineChart"></div>
</div>

<div class="footer">数据来源: Tushare · 生成时间: 2026-07-03 · 仅供学习参考，不构成投资建议</div>

<script>
    const chart = echarts.init(document.getElementById('klineChart'));

    const dates = {json.dumps(dates, ensure_ascii=False)};
    const ohlc = {json.dumps(ohlc, ensure_ascii=False)};
    const volumes = {json.dumps(volumes, ensure_ascii=False)};
    const volColors = {json.dumps(vol_colors, ensure_ascii=False)};

    // 计算MA线
    function calcMA(data, n) {{
        const result = [];
        for (let i = 0; i < data.length; i++) {{
            if (i < n - 1) {{
                result.push(null);
                continue;
            }}
            let sum = 0;
            for (let j = 0; j < n; j++) {{
                sum += data[i - j][1]; // close price
            }}
            result.push((sum / n).toFixed(2));
        }}
        return result;
    }}

    const ma5 = calcMA(ohlc, 5);
    const ma10 = calcMA(ohlc, 10);
    const ma20 = calcMA(ohlc, 20);
    const ma60 = calcMA(ohlc, 60);

    const option = {{
        animation: false,
        tooltip: {{
            trigger: 'axis',
            axisPointer: {{
                type: 'cross',
                crossStyle: {{ color: '#999' }}
            }},
            formatter: function(params) {{
                const date = params[0].axisValue;
                let html = '<div style="font-weight:600;margin-bottom:6px;">' + date + '</div>';
                const item = ohlc[params[0].dataIndex];
                if (item) {{
                    const [open, close, low, high] = item;
                    const color = close >= open ? '#e74c3c' : '#27ae60';
                    const vol = volumes[params[0].dataIndex];
                    html += '<div style="line-height:1.8;">';
                    html += '<span style="color:#999;">开盘</span> <span style="float:right;font-weight:600;">' + open.toFixed(2) + '</span><br>';
                    html += '<span style="color:#999;">收盘</span> <span style="float:right;font-weight:600;color:' + color + ';">' + close.toFixed(2) + '</span><br>';
                    html += '<span style="color:#999;">最高</span> <span style="float:right;color:#e74c3c;">' + high.toFixed(2) + '</span><br>';
                    html += '<span style="color:#999;">最低</span> <span style="float:right;color:#27ae60;">' + low.toFixed(2) + '</span><br>';
                    html += '<span style="color:#999;">成交量</span> <span style="float:right;">' + (vol/10000).toFixed(1) + '万手</span><br>';
                    html += '</div>';
                }}
                return html;
            }}
        }},
        axisPointer: {{
            link: [{{ xAxisIndex: 'all' }}]
        }},
        grid: [
            {{
                left: '6%',
                right: '4%',
                top: '8%',
                height: '58%'
            }},
            {{
                left: '6%',
                right: '4%',
                top: '72%',
                height: '18%'
            }}
        ],
        xAxis: [
            {{
                type: 'category',
                data: dates,
                boundaryGap: true,
                axisLine: {{ lineStyle: {{ color: '#ccc' }} }},
                axisLabel: {{ color: '#999', fontSize: 11 }},
                splitLine: {{ show: false }},
                axisTick: {{ show: false }},
                min: 'dataMin',
                max: 'dataMax'
            }},
            {{
                type: 'category',
                gridIndex: 1,
                data: dates,
                boundaryGap: true,
                axisLine: {{ lineStyle: {{ color: '#ccc' }} }},
                axisLabel: {{ color: '#999', fontSize: 11 }},
                splitLine: {{ show: false }},
                axisTick: {{ show: false }},
                min: 'dataMin',
                max: 'dataMax'
            }}
        ],
        yAxis: [
            {{
                scale: true,
                splitArea: {{ show: true }},
                axisLine: {{ show: false }},
                axisLabel: {{ color: '#999', fontSize: 11, formatter: function(v) {{ return '¥' + v.toFixed(2); }} }},
                splitLine: {{ lineStyle: {{ color: '#f0f0f0' }} }}
            }},
            {{
                gridIndex: 1,
                splitNumber: 2,
                axisLine: {{ show: false }},
                axisLabel: {{ color: '#999', fontSize: 11, formatter: function(v) {{ return (v/10000).toFixed(0) + '万'; }} }},
                splitLine: {{ lineStyle: {{ color: '#f0f0f0' }} }}
            }}
        ],
        dataZoom: [
            {{
                type: 'inside',
                xAxisIndex: [0, 1],
                start: 0,
                end: 100
            }},
            {{
                show: true,
                xAxisIndex: [0, 1],
                type: 'slider',
                top: '93%',
                start: 0,
                end: 100,
                height: 20,
                borderColor: '#e0e0e0',
                fillerColor: 'rgba(52,152,219,0.1)',
                handleStyle: {{
                    color: '#3498db',
                    borderColor: '#3498db'
                }}
            }}
        ],
        series: [
            {{
                name: 'K线',
                type: 'candlestick',
                data: ohlc,
                itemStyle: {{
                    color: '#e74c3c',        // 涨 - 红色
                    color0: '#27ae60',       // 跌 - 绿色
                    borderColor: '#e74c3c',
                    borderColor0: '#27ae60'
                }},
                markPoint: {{
                    symbol: 'pin',
                    symbolSize: 40,
                    data: [
                        {{
                            name: '最高',
                            type: 'max',
                            valueDim: 'highest',
                            itemStyle: {{ color: '#e74c3c' }},
                            label: {{ formatter: '{{c}}', fontSize: 10 }}
                        }},
                        {{
                            name: '最低',
                            type: 'min',
                            valueDim: 'lowest',
                            itemStyle: {{ color: '#27ae60' }},
                            label: {{ formatter: '{{c}}', fontSize: 10 }}
                        }}
                    ]
                }},
                markLine: {{
                    symbol: ['none', 'none'],
                    data: [
                        {{
                            name: '收盘均价',
                            type: 'average',
                            valueDim: 'close',
                            label: {{
                                formatter: '均价: {{c}}',
                                position: 'end',
                                fontSize: 11,
                                color: '#7f8c8d'
                            }},
                            lineStyle: {{ color: '#7f8c8d', type: 'dashed', width: 1 }}
                        }}
                    ]
                }}
            }},
            {{
                name: 'MA5',
                type: 'line',
                data: ma5,
                smooth: true,
                symbol: 'none',
                lineStyle: {{ width: 1, color: '#f39c12' }},
                z: 5
            }},
            {{
                name: 'MA10',
                type: 'line',
                data: ma10,
                smooth: true,
                symbol: 'none',
                lineStyle: {{ width: 1, color: '#3498db' }},
                z: 5
            }},
            {{
                name: 'MA20',
                type: 'line',
                data: ma20,
                smooth: true,
                symbol: 'none',
                lineStyle: {{ width: 1, color: '#9b59b6' }},
                z: 5
            }},
            {{
                name: 'MA60',
                type: 'line',
                data: ma60,
                smooth: true,
                symbol: 'none',
                lineStyle: {{ width: 1, color: '#e67e22', opacity: 0.6 }},
                z: 5
            }},
            {{
                name: '成交量',
                type: 'bar',
                xAxisIndex: 1,
                yAxisIndex: 1,
                data: volumes.map((v, i) => ({{
                    value: v,
                    itemStyle: {{ color: volColors[i] }}
                }})),
                barWidth: '60%'
            }}
        ],
        legend: {{
            data: ['K线', 'MA5', 'MA10', 'MA20', 'MA60', '成交量'],
            top: '2%',
            left: '6%',
            textStyle: {{ fontSize: 12, color: '#666' }},
            itemWidth: 20,
            itemHeight: 12
        }},
        visualMap: {{
            show: false,
            pieces: [
                {{ min: 0, color: '#27ae60' }},
                {{ max: 0, color: '#e74c3c' }}
            ]
        }}
    }};

    chart.setOption(option);
    window.addEventListener('resize', () => chart.resize());
</script>

</body>
</html>"""

output_path = "/Users/goodin/workbuddy/在线实习/outputs/smic_kline_panel.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"HTML 面板已生成: {output_path}")
print(f"数据条数: {len(records)}")
