import time
import requests
from lark_oapi import Client, JSON
from lark_oapi.api.bitable.v1 import *
import sys

# 硬编码凭证
APP_ID = 'cli_a914c526d5f8dbc6'
APP_SECRET = 'S9cKhqZV9EoL28V4l6mUVhEmm0OThBEa'
APP_TOKEN = 'RKL5bwaGga83QSsn9gacF8BYngf'
TABLE_ID = 'tblqtEtoeQjInqh5'

# 配置参数
TARGET_URL = "https://www.baidu.com"
CHECK_INTERVAL = 60  # 1分钟
LATENCY_THRESHOLD = 0  # 强制设置为0，确保立即触发报警

# 飞书客户端初始化
client = Client.builder() \
    .app_id(APP_ID) \
    .app_secret(APP_SECRET) \
    .log_level(3) \
    .build()

def check_latency(url):
    """检测目标URL的延迟"""
    try:
        start_time = time.time()
        response = requests.get(url, timeout=10)
        latency = int((time.time() - start_time) * 1000)  # 转换为毫秒
        
        if response.status_code == 200:
            return latency, True
        else:
            return latency, False
    except Exception as e:
        print(f"请求失败: {e}")
        return None, False

def print_warning(message):
    """在控制台打印红色警告"""
    RED = '\033[91m'
    RESET = '\033[0m'
    print(f"{RED}{message}{RESET}")

def write_to_feishu(timestamp, url, latency):
    """将数据写入飞书多维表格"""
    try:
        # 创建记录请求
        req = CreateAppTableRecordRequest.builder() \
            .app_token(APP_TOKEN) \
            .table_id(TABLE_ID) \
            .app_table_record(AppTableRecord.builder()
                .fields({
                    "时间": timestamp,
                    "目标URL": url,
                    "延迟(ms)": latency
                })
                .build()) \
            .build()
        
        # 发送请求
        resp = client.bitable.v1.app_table_record.create(req)
        
        if resp.code == 0:
            print(f"数据已写入飞书表格，记录ID: {resp.data.record.record_id}")
            return True
        else:
            print(f"写入飞书失败: {resp.msg}")
            return False
            
    except Exception as e:
        print(f"写入飞书时发生异常: {e}")
        return False

def main():
    print(f"开始监控 {TARGET_URL}，检查间隔: {CHECK_INTERVAL}秒")
    print(f"延迟阈值: {LATENCY_THRESHOLD}ms (强制设置为0确保立即触发)")
    
    while True:
        try:
            # 获取当前时间戳
            current_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            
            # 检测延迟
            latency, success = check_latency(TARGET_URL)
            
            if success and latency is not None:
                print(f"[{current_time}] 检测成功 - 延迟: {latency}ms")
                
                # 检查是否超过阈值（由于阈值为0，所有检测都会触发）
                if latency > LATENCY_THRESHOLD:
                    warning_msg = f"⚠️  警告: 延迟 {latency}ms 超过阈值 {LATENCY_THRESHOLD}ms!"
                    print_warning(warning_msg)
                    
                    # 写入飞书多维表格
                    write_to_feishu(current_time, TARGET_URL, latency)
            else:
                error_msg = f"[{current_time}] 检测失败"
                print_warning(error_msg)
                
                # 即使检测失败也写入飞书（延迟记为-1表示失败）
                write_to_feishu(current_time, TARGET_URL, -1)
            
            # 等待下一次检测
            time.sleep(CHECK_INTERVAL)
            
        except KeyboardInterrupt:
            print("\n监控已停止")
            break
        except Exception as e:
            print(f"监控过程中发生异常: {e}")
            time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()