# 多币种价格监控系统

一个基于Python的多币种价格监控系统，支持通过Phantom API监控多个加密货币的价格，并在价格达到目标值时通过微信推送通知。

## 功能特点

- 🔔 **多币种监控**：同时监控多个加密货币的价格
- ⏰ **智能推送**：每个币种每天只推送一次通知，避免重复打扰
- 🕛 **自动重置**：每天0点自动重置推送状态
- 📱 **微信通知**：通过Server酱服务发送微信推送
- 🛡️ **错误处理**：完善的错误处理和状态监控
- 📊 **状态监控**：实时显示各币种监控状态

## 安装要求

### 系统要求

- Python 3.7+
- 网络连接

### Python依赖

```bash
pip install requests
```

## 配置说明

### 1. 微信推送配置

在代码中配置Server酱的SendKey：

```python
WECHAT_PUSH_ENABLED = True
SERVERCHAN_KEY = "你的Server酱SendKey"
```

### 2. 币种监控配置

在 `MONITOR_CONFIGS` 列表中配置要监控的币种：

```python
MONITOR_CONFIGS = [
    {
        "name": "JLP",                    # 币种名称
        "url": "https://api.phantom.app/...",  # Phantom API地址
        "target_price": 4,                # 目标价格
        "check_interval": 300             # 检查间隔(秒)
    },
    # 添加更多币种...
]
```

### 获取Phantom API地址

1. 访问 [Phantom](https://phantom.app/)
2. 找到对应代币的API端点
3. 替换配置中的URL地址

### 获取Server酱SendKey

1. 访问 [Server酱](https://sct.ftqq.com/)
2. 注册并获取SendKey
3. 在代码中配置SendKey

## 使用方法

### 运行监控程序

```bash
python price_monitor.py
```

### 程序输出示例

```
🚀 多币种价格监控程序启动...
📌 每个币种每天只会在第一次触发价格条件时推送一次通知

🔧 监控配置:
  1. JLP: 目标价格 4, 检查间隔 300秒

🔍 测试API端点连通性...
🧪 测试 JLP API端点...
[JLP] 测试状态码: 200
[JLP] ✅ API测试成功，当前价格: 4.2

⏰ 检查 JLP...
[JLP] 🔍 正在检查价格...
[JLP] 💰 当前价格: 3.5, 目标价格: 4
[JLP] 🚨 请注意: JLP当前价格 3.5 低于或等于目标价格 4
微信通知发送成功
[JLP] 📝 已标记为今日已推送
```

## 功能详解

### 推送机制

- 每个币种独立计算推送状态
- 每天0点自动重置所有币种的推送状态
- 只有价格触发条件且当天未推送过才会发送通知
- 微信推送成功后才标记为已推送

### 错误处理

- 网络请求超时处理
- JSON解析错误处理
- API业务错误识别（如"Price not supported"）
- 错误计数和状态跟踪

### 状态监控

程序会定期显示各币种状态：

```
📊 当前币种状态汇总:
  JLP:
    推送状态: ✅ 已推送
    最后成功: 14:30:25
    错误统计: 🟢 正常
当前时间: 2024-01-15 14:35:30
```

## 故障排除

### 常见问题

1. **API返回 "Price not supported for this asset"**
   - 检查资产地址是否正确
   - 确认该资产在Phantom支持列表中
   - 尝试使用其他价格API

2. **微信推送失败**
   - 检查Server酱SendKey是否正确
   - 确认网络连接正常
   - 查看Server酱服务状态

3. **程序运行异常**
   - 检查Python版本是否符合要求
   - 确认已安装requests库
   - 查看详细的错误日志

### 日志说明

- 🔍：正在检查价格
- 💰：价格信息
- 🚨：触发价格条件
- ✅：操作成功
- ❌：操作失败
- ⚠️：警告信息
- 📝：状态更新

## 自定义扩展

### 添加新的价格API

可以修改 `check_single_price` 函数来支持其他价格API：

```python
def check_single_price(config):
    # 使用其他API替换Phantom API
    # 确保返回格式包含price字段
    pass
```

### 添加其他通知方式

可以扩展 `send_wechat_notification` 函数来支持其他通知方式：

```python
def send_other_notification(title, message):
    # 添加钉钉、Telegram等其他通知方式
    pass
```

## 注意事项

1. **API限制**：注意Phantom API的调用频率限制
2. **网络稳定性**：确保运行环境的网络连接稳定
3. **服务可用性**：Server酱服务可能偶尔不可用
4. **数据准确性**：价格数据仅供参考，请以交易所数据为准

## 许可证

本项目仅供学习和个人使用，请遵守相关API的使用条款。

## 更新日志

### v1.0.0

- 初始版本发布
- 支持多币种监控
- 每日推送限制
- 微信通知功能

---

如有问题或建议，请提交Issue或联系开发者。
