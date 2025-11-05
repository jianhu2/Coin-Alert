# -*- coding: utf-8 -*-
import requests
import time
import json
from datetime import datetime, date
from typing import Dict, List

# 监控配置列表 - 可以添加多个币种
MONITOR_CONFIGS = [
    {
        "name": "JLP",
        "url": "https://api.phantom.app/price/v1/solana:101/address/27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4",
        "target_price": 4,
        "check_interval": 300
    },
    {
        "name": "V2EX",
        "url": "https://api.phantom.app/price/v1/solana:101/address/9raUVuzeWUk53co63M4WXLWPWE4Xc6Lpn7RS9dnkpump",
        "target_price": 0.002,
         "check_interval": 300
     },
     {
         "name": "ETH",
         "url": "https://api.phantom.app/price/v1/solana:101/address/7vfCXTUXx5WJV5JADk17DUJ4ksgau7utNKj4b963voxs",
         "target_price": 2800,
         "check_interval": 600
     }
]

# 微信推送配置（使用Server酱服务）
WECHAT_PUSH_ENABLED = True  # 设为False禁用微信推送
SERVERCHAN_KEY = "xxxx"  # 替换为你的实际key

# 全局推送状态记录
# 结构: {coin_name: {"last_push_date": date, "has_pushed_today": bool}}
push_status: Dict[str, Dict] = {}

def initialize_push_status():
    """初始化所有币种的推送状态"""
    global push_status
    for config in MONITOR_CONFIGS:
        coin_name = config["name"]
        if coin_name not in push_status:
            push_status[coin_name] = {
                "last_push_date": None,
                "has_pushed_today": False
            }
    print(f"已初始化 {len(push_status)} 个币种的推送状态")

def send_wechat_notification(title, message):
    """发送微信通知"""
    if not WECHAT_PUSH_ENABLED:
        print("微信推送已禁用")
        return

    url = f"https://sctapi.ftqq.com/{SERVERCHAN_KEY}.send"
    data = {
        "title": title,
        "desp": message
    }
    try:
        response = requests.post(url, data=data)
        response.raise_for_status()
        print("微信通知发送成功")
        return True
    except requests.RequestException as e:
        print(f"微信通知发送失败: {e}")
        return False

def check_and_update_push_status(coin_name: str) -> bool:
    """
    检查并更新指定币种的推送状态
    返回: 今天是否已经推送过(True=已推送, False=未推送)
    """
    global push_status
    
    current_date = datetime.now().date()
    
    # 确保币种状态存在
    if coin_name not in push_status:
        push_status[coin_name] = {
            "last_push_date": None,
            "has_pushed_today": False
        }
    
    coin_status = push_status[coin_name]
    
    # 如果是新的一天，重置推送状态
    if coin_status["last_push_date"] != current_date:
        coin_status["last_push_date"] = current_date
        coin_status["has_pushed_today"] = False
        print(f"[{coin_name}] 🎯 新的一天开始，推送状态已重置")
        return False  # 新的一天，还未推送
    
    return coin_status["has_pushed_today"]

def mark_coin_as_pushed(coin_name: str):
    """标记指定币种今天已经推送过"""
    global push_status
    if coin_name in push_status:
        push_status[coin_name]["has_pushed_today"] = True
        print(f"[{coin_name}] 📝 已标记为今日已推送")

def check_single_price(config: Dict) -> bool:
    """
    检查单个币种的价格
    config: 包含币种配置的字典
    返回: 是否成功检查
    """
    coin_name = config["name"]
    url = config["url"]
    target_price = config["target_price"]
    
    try:
        # 检查推送状态
        already_pushed = check_and_update_push_status(coin_name)
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Connection': 'keep-alive',
        }

        print(f"[{coin_name}] 🔍 正在检查价格...")
        response = requests.get(url, headers=headers, timeout=10)
      #  print(f"[{coin_name}] 📄 响应内容前200字符: {response.text[:200]}")

        response.raise_for_status()

        # 再次确认内容不为空
        if not response.text.strip():
            print(f"[{coin_name}] ❌ 响应内容为空")
            return False

        data = response.json()

        current_price = data.get("price")
        if current_price is None:
            print(f"[{coin_name}] ❌ 返回数据中未找到price字段")
            return False

        print(f"[{coin_name}] 💰 当前价格: {current_price}, 目标价格: {target_price}")

        # 检查价格条件
        if current_price <= target_price:
            # 如果今天还没有推送过，则发送通知
            if not already_pushed:
                msg = f"请注意: {coin_name}当前价格 {current_price} 低于或等于目标价格 {target_price}"
                print(f"[{coin_name}] 🚨 {msg}")
                
                # 发送微信通知
                push_result = send_wechat_notification(f"{coin_name}价格监控提醒", msg)
                if push_result:
                    mark_coin_as_pushed(coin_name)  # 只有发送成功才标记为已推送
                return True
            else:
                print(f"[{coin_name}] ⚠️  价格已触发({current_price} <= {target_price})，但今天已推送过通知")
        else:
            print(f"[{coin_name}] ✅ 价格正常({current_price} > {target_price})")

        return True

    except requests.RequestException as e:
        print(f"[{coin_name}] ❌ 请求出错: {e}")
        return False
    except ValueError:
        print(f"[{coin_name}] ❌ 返回内容不是合法的 JSON 格式")
        return False
    except Exception as e:
        print(f"[{coin_name}] ❌ 发生未知错误: {e}")
        return False

def get_min_check_interval() -> int:
    """获取所有配置中最小的检查间隔"""
    return min(config["check_interval"] for config in MONITOR_CONFIGS)

def print_current_status():
    """打印当前所有币种的推送状态"""
    print("\n" + "="*50)
    print("📊 当前币种推送状态:")
    current_date = datetime.now().date()
    for coin_name, status in push_status.items():
        push_status_text = "已推送" if status["has_pushed_today"] else "未推送"
        last_date = status["last_push_date"] or "从未"
        print(f"  {coin_name}: {push_status_text} (最后更新: {last_date})")
    print(f"当前日期: {current_date}")
    print("="*50 + "\n")

def main():
    print("🚀 多币种价格监控程序启动...")
    print("📌 每个币种每天只会在第一次触发价格条件时推送一次通知")
    print("🕛 每天0点自动重置推送状态")
    
    # 初始化推送状态
    initialize_push_status()
    
    # 显示监控配置
    print("\n🔧 监控配置:")
    for i, config in enumerate(MONITOR_CONFIGS, 1):
        print(f"  {i}. {config['name']}: 监控预警价格 {config['target_price']}, 检查间隔 {config['check_interval']}秒")
    
    # 计算每个币种的上次检查时间
    last_check_times = {config["name"]: 0 for config in MONITOR_CONFIGS}
    
    # 状态打印计数器
    status_print_counter = 0
    
    while True:
        current_time = time.time()
        
        for config in MONITOR_CONFIGS:
            coin_name = config["name"]
            check_interval = config["check_interval"]
            
            # 检查是否到了该币种的检查时间
            if current_time - last_check_times[coin_name] >= check_interval:
                print(f"\n⏰ 检查 {coin_name}...")
                check_single_price(config)
                last_check_times[coin_name] = current_time
        
        # 每10次循环打印一次状态
        status_print_counter += 1
        if status_print_counter >= 10:
            print_current_status()
            status_print_counter = 0
        
        # 使用最小的检查间隔作为休眠时间
        sleep_time = get_min_check_interval()
        print(f"💤 休眠 {sleep_time} 秒后继续检查...")
        time.sleep(sleep_time)

if __name__ == "__main__":
    main()

