#!/usr/bin/env python3
"""
PC Information Demo
MCP 서버의 기능을 시연하는 데모 스크립트
"""

import json
import subprocess
import sys
from datetime import datetime

def run_command(cmd):
    """명령어 실행"""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return json.loads(result.stdout)
    except Exception as e:
        return {"error": str(e)}

def demo_pc_info():
    """PC 정보 데모"""
    print("🖥️  PC Information Server Demo")
    print("=" * 50)
    print(f"실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # 시스템 정보
    print("📋 시스템 정보:")
    system_info = run_command([sys.executable, "simple_pc_info_server.py", "system"])
    if "error" not in system_info:
        print(f"  플랫폼: {system_info.get('platform', 'N/A')}")
        print(f"  호스트명: {system_info.get('hostname', 'N/A')}")
        print(f"  아키텍처: {system_info.get('architecture', 'N/A')}")
    print()
    
    # CPU 정보
    print("⚡ CPU 정보:")
    cpu_info = run_command([sys.executable, "simple_pc_info_server.py", "cpu"])
    if "error" not in cpu_info:
        print(f"  물리 코어: {cpu_info.get('cpu_count_physical', 'N/A')}개")
        print(f"  논리 코어: {cpu_info.get('cpu_count_logical', 'N/A')}개")
        print(f"  CPU 사용률: {cpu_info.get('cpu_percent', 'N/A')}%")
    print()
    
    # 메모리 정보
    print("💾 메모리 정보:")
    memory_info = run_command([sys.executable, "simple_pc_info_server.py", "memory"])
    if "error" not in memory_info:
        print(f"  총 메모리: {memory_info.get('total_memory_gb', 'N/A')}GB")
        print(f"  사용 메모리: {memory_info.get('used_memory_gb', 'N/A')}GB")
        print(f"  메모리 사용률: {memory_info.get('memory_percent', 'N/A')}%")
    print()
    
    # 디스크 정보 (첫 번째 디스크만)
    print("💿 디스크 정보 (메인 디스크):")
    disk_info = run_command([sys.executable, "simple_pc_info_server.py", "disk"])
    if "error" not in disk_info and disk_info:
        main_disk = disk_info[0]  # 첫 번째 디스크
        print(f"  장치: {main_disk.get('device', 'N/A')}")
        print(f"  총 용량: {main_disk.get('total_gb', 'N/A')}GB")
        print(f"  사용 용량: {main_disk.get('used_gb', 'N/A')}GB")
        print(f"  사용률: {main_disk.get('percent', 'N/A')}%")
    print()
    
    # 네트워크 정보
    print("🌐 네트워크 정보:")
    network_info = run_command([sys.executable, "simple_pc_info_server.py", "network"])
    if "error" not in network_info:
        print(f"  송신 바이트: {network_info.get('bytes_sent', 'N/A'):,}")
        print(f"  수신 바이트: {network_info.get('bytes_recv', 'N/A'):,}")
        print(f"  송신 패킷: {network_info.get('packets_sent', 'N/A'):,}")
        print(f"  수신 패킷: {network_info.get('packets_recv', 'N/A'):,}")
    print()
    
    # 프로세스 정보 (상위 3개)
    print("🔄 실행 중인 프로세스 (상위 3개):")
    processes_info = run_command([sys.executable, "simple_pc_info_server.py", "processes"])
    if "error" not in processes_info and processes_info:
        for i, proc in enumerate(processes_info[:3]):
            print(f"  {i+1}. {proc.get('name', 'N/A')} (PID: {proc.get('pid', 'N/A')})")
            print(f"     CPU: {proc.get('cpu_percent', 'N/A')}%, 메모리: {proc.get('memory_percent', 'N/A')}%")
    print()
    
    # 배터리 정보
    print("🔋 배터리 정보:")
    battery_info = run_command([sys.executable, "simple_pc_info_server.py", "battery"])
    if "error" not in battery_info and battery_info:
        if "percent" in battery_info:
            print(f"  배터리 잔량: {battery_info.get('percent', 'N/A')}%")
            print(f"  충전 상태: {'충전 중' if battery_info.get('power_plugged') else '배터리 사용 중'}")
        else:
            print("  배터리 정보 없음 (데스크톱)")
    print()
    
    print("✅ 데모 완료!")
    print("\nClaude Desktop에서 MCP 서버를 설정하면 더 자세한 정보를 얻을 수 있습니다.")

if __name__ == "__main__":
    demo_pc_info()
