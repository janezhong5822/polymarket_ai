# Polymarket AI 自动交易机器人

一个基于多个AI模型（DeepSeek、OpenAI、Gemini、Grok）的 Polymarket 自动交易系统。该系统能够分析预测事件、聚合AI预测结果、并根据设定的概率阈值自动执行交易。

## 核心功能

### 1. Polymarket API 对接 ✅
- **获取市场数据**: 从 GAMMA API获取活动事件和市场信息
- **API 集成**: 完整的 CLOB API 集成用于订单执行
- **订单管理**: 创建买入/卖出订单、撤销订单、查看历史记录

### 2. AI SDK 集成 ✅
- **多个 AI 提供商**: DeepSeek、OpenAI、Gemini、Grok
- **灵活的 API 密钥管理**: 通过 .env 文件配置
- **标准化提示词生成**: 为每个预测事件生成一致的分析提示

### 3. 概率投票系统 ✅
- **多模型聚合**: 收集来自多个 AI 模型的预测
- **统计分析**: 计算平均值、标准差、置信度
- **智能决策**: 基于共识概率和模型一致性做出交易决策

### 4. 自动交易逻辑 ✅
- **阈值判定**: 当 YES 概率 ≥ 90% 时触发买入
- **风险管理**: 考虑模型之间的分歧程度
- **订单执行**: 自动提交、跟踪和管理订单

### 5. 异常处理与监控 ✅
- **全面的异常处理**: API 错误、网络问题、订单失败等
- **日志系统**: 结构化日志记录所有操作
- **错误恢复**: 自动重试机制和降级策略

## 项目结构

```
polymarket_ai/
├── config/                  # 配置管理
│   ├── __init__.py
│   └── settings.py         # 中央配置文件
│
├── polymarket/             # Polymarket API 模块
│   ├── __init__.py
│   ├── models.py           # 数据模型 (Event, Market, Order)
│   ├── gamma_client.py     # Gamma API 客户端 (市场数据)
│   └── clob_client.py      # CLOB API 客户端 (交易)
│
├── ai/                     # AI 集成模块
│   ├── __init__.py
│   ├── prompt_generator.py # 提示词生成器
│   ├── ai_clients.py       # AI 客户端 (DeepSeek, OpenAI, Gemini, Grok)
│   └── probability_voter.py # 概率投票系统
│
├── trading/                # 交易逻辑模块
│   ├── __init__.py
│   ├── trading_engine.py   # 主交易引擎
│   └── order_manager.py    # 订单管理和追踪
│
├── utils/                  # 工具模块
│   ├── __init__.py
│   ├── logger.py           # 日志配置
│   └── exception_handler.py # 异常处理
│
├── tests/                  # 测试模块
│   ├── __init__.py
│   ├── test_polymarket_api.py
│   ├── test_ai_integration.py
│   └── test_trading_logic.py
│
├── logs/                   # 日志目录
├── requirements.txt        # Python 依赖
├── main.py                # 主应用程序
├── examples.py            # 使用示例
└── README.md              # 项目文档
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写你的 API 密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# Polymarket 配置
POLYMARKET_HOST=https://clob.polymarket.com
POLYMARKET_CHAIN_ID=137
PRIVATE_KEY=your_private_key_here
WALLET_ADDRESS=your_wallet_address_here

# AI API 密钥
DEEPSEEK_API_KEY=your_deepseek_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
GROK_API_KEY=your_grok_api_key_here

# 交易配置
PROBABILITY_THRESHOLD=0.90
ORDER_SIZE=10
```


### 3. 运行主应用

```bash
python main.py
```

## 使用示例

### 示例 1: 获取活动事件

```python
from polymarket import GammaClient

client = GammaClient()
events = client.get_active_events(limit=5)

for event in events:
    print(f"{event.title} - {event.id}")
    for market in event.markets:
        print(f"  - {market.question}")
```

### 示例 2: AI 预测分析

```python
from trading import TradingEngine

engine = TradingEngine()

# 获取多个 AI 模型的预测
predictions = engine.get_ai_predictions(
    "Will Bitcoin reach $100k by 2025?"
)

# 投票合并预测
voting_result = engine.vote_on_predictions(predictions)

# 检查是否应该下单
if engine.should_place_order(voting_result, "BUY"):
    print("满足下单条件")
```

### 示例 3: 订单管理

```python
from trading import OrderManager

order_manager = OrderManager()

# 添加订单
order = order_manager.add_order(
    order_id="ORDER_001",
    token_id="TOKEN_ID",
    side="BUY",
    size=10,
    price=0.50,
    reason="AI prediction"
)

# 更新订单状态
order_manager.update_order_status("ORDER_001", "FILLED")

# 获取统计信息
stats = order_manager.get_statistics()
print(f"总订单: {stats['total_orders']}")
```

### 示例 4: 完整工作流

```python
from trading import TradingEngine

engine = TradingEngine()

# 分析并自动交易
order_id = engine.analyze_and_trade(
    event_title="Will Ethereum reach $3000?",
    token_id="TOKEN_ID",
    side="BUY"
)

if order_id:
    print(f"订单已下单: {order_id}")
```

## API 参考

### GammaClient (市场数据)

```python
gamma = GammaClient()

# 获取活动事件
events = gamma.get_active_events(limit=5)

# 按 slug 获取事件
event = gamma.get_event_by_slug("will-bitcoin-reach-100k")

# 获取市场
markets = gamma.get_markets(limit=10)

# 获取市场价格
price = gamma.get_price_by_token_id("token_id")
```

### ClobClient (交易)

```python
clob = ClobClient()

# 创建和发布订单
response = clob.create_and_post_order(
    token_id="TOKEN_ID",
    price=0.50,
    size=10,
    side="BUY"
)

# 获取开放订单
orders = clob.get_open_orders()

# 获取交易历史
trades = clob.get_trades(limit=100)

# 撤销订单
clob.cancel_order("order_id")
```

### TradingEngine (交易引擎)

```python
engine = TradingEngine()

# 获取 AI 预测
predictions = engine.get_ai_predictions("question")

# 投票合并
result = engine.vote_on_predictions(predictions)

# 下单
order_id = engine.place_order("token_id", "BUY", 10)

# 完整工作流
order_id = engine.analyze_and_trade("title", "token_id")
```

### OrderManager (订单管理)

```python
manager = OrderManager()

# 添加订单
order = manager.add_order(...)

# 更新状态
manager.update_order_status("order_id", "FILLED")

# 获取统计
stats = manager.get_statistics()

# 导出为 CSV
manager.export_csv("orders.csv")
```

## 测试

运行所有测试：

```bash
pytest tests/
```

运行特定测试：

```bash
pytest tests/test_polymarket_api.py
pytest tests/test_ai_integration.py
pytest tests/test_trading_logic.py
```

或使用提供的测试脚本：

```bash
python -m tests.test_polymarket_api
python -m tests.test_ai_integration
python -m tests.test_trading_logic
```

## 配置详解

| 配置项 | 说明 | 默认值 |
|------|------|-------|
| `POLYMARKET_HOST` | Polymarket CLOB API 地址 | https://clob.polymarket.com |
| `POLYMARKET_CHAIN_ID` | 区块链 ID (137=Polygon) | 137 |
| `PROBABILITY_THRESHOLD` | 触发交易的概率阈值 (0-1) | 0.90 |
| `ORDER_SIZE` | 默认订单大小 | 10 |
| `LOG_LEVEL` | 日志级别 | INFO |
| `REQUEST_TIMEOUT` | API 请求超时时间 | 30 |
| `MAX_RETRIES` | API 失败重试次数 | 3 |

## 概率投票系统

系统从多个 AI 模型收集预测，并进行以下分析：

1. **平均概率**: 所有模型预测的平均值
2. **范围**: 最小值和最大值
3. **标准差**: 衡量模型之间的一致性
4. **置信度**: 如果标准差 < 10，则认为置信度高

示例结果：
```json
{
    "yes_probability": {
        "mean": 85.5,
        "min": 78,
        "max": 92,
        "std_dev": 5.2
    },
    "no_probability": {
        "mean": 14.5,
        "min": 8,
        "max": 22,
        "std_dev": 5.2
    }
}
```

## 异常处理

系统包含全面的异常处理：

- **API 错误**: 自动重试机制
- **认证失败**: 检查 API 密钥
- **网络问题**: 等待后重试
- **订单失败**: 记录并通知
- **余额不足**: 提示用户充值

所有错误都被记录到日志文件中，位于 `logs/` 目录。

## 安全建议

1. **保护私钥**:
   - 不要在代码中硬编码私钥
   - 使用环境变量或密钥管理系统
   - 定期轮换密钥

2. **API 密钥管理**:
   - 在不同环境使用不同的密钥
   - 监控 API 使用情况
   - 设置支出限额

3. **日志管理**:
   - 定期清理日志文件
   - 不在日志中记录敏感信息
   - 安全地存储日志

4. **交易参数**:
   - 从小额订单开始
   - 定期监控交易表现
   - 根据需要调整参数

## 故障排除

### 问题 1: "No AI clients configured"
**解决方案**: 确保在 .env 文件中配置了至少一个 AI API 密钥。

### 问题 2: "CLOB client error"
**解决方案**: 
- 检查私钥和钱包地址是否正确
- 确保安装了 py-clob-client: `pip install py-clob-client`

### 问题 3: "Request timeout"
**解决方案**: 增加 `REQUEST_TIMEOUT` 值或检查网络连接。

### 问题 4: "Invalid token ID"
**解决方案**: 确保使用的 token ID 来自 Gamma API 返回的有效市场。

## 扩展和优化

### 添加新的 AI 提供商
1. 在 `ai/ai_clients.py` 中创建新的客户端类
2. 继承 `AIClient` 基类
3. 实现 `predict()` 方法

### 优化交易策略
编辑 `trading/trading_engine.py` 中的 `should_place_order()` 方法来自定义交易逻辑。

### 监控和告警
在 `utils/exception_handler.py` 中集成 Slack、Email 等告警服务。

## 性能指标

- **API 响应时间**: 平均 < 2 秒
- **AI 预测生成**: 平均 3-10 秒 (取决于提供商)
- **订单执行**: < 1 秒
- **系统吞吐量**: 支持实时分析多个事件

## 许可证

MIT License

## 联系和支持

如有问题或建议，请提交 Issue 或联系开发者。

---

**最后更新**: 2026年2月3日
**版本**: 1.0.0
