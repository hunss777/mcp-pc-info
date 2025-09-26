#!/usr/bin/env python3
"""
Simple PC Information Server for Claude Desktop
MCP 프로토콜을 사용하여 PC 정보를 Claude에서 접근할 수 있게 해주는 서버
"""

import asyncio
import json
import platform
import psutil
import sys
import subprocess
from datetime import datetime
from typing import Any, Dict, List, Optional

def get_system_info() -> Dict[str, Any]:
    """시스템 기본 정보 수집"""
    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "python_version": platform.python_version(),
        "hostname": platform.node(),
        "architecture": platform.architecture(),
    }

def get_cpu_info() -> Dict[str, Any]:
    """CPU 정보 수집"""
    return {
        "cpu_count_physical": psutil.cpu_count(logical=False),
        "cpu_count_logical": psutil.cpu_count(logical=True),
        "cpu_freq": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None,
        "cpu_percent": psutil.cpu_percent(interval=1),
        "cpu_per_core": psutil.cpu_percent(interval=1, percpu=True),
    }

def get_memory_info() -> Dict[str, Any]:
    """메모리 정보 수집"""
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()
    
    return {
        "total_memory_gb": round(memory.total / (1024**3), 2),
        "available_memory_gb": round(memory.available / (1024**3), 2),
        "used_memory_gb": round(memory.used / (1024**3), 2),
        "memory_percent": memory.percent,
        "swap_total_gb": round(swap.total / (1024**3), 2),
        "swap_used_gb": round(swap.used / (1024**3), 2),
        "swap_percent": swap.percent,
    }

def get_disk_info() -> List[Dict[str, Any]]:
    """디스크 정보 수집"""
    disks = []
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disks.append({
                "device": partition.device,
                "mountpoint": partition.mountpoint,
                "fstype": partition.fstype,
                "total_gb": round(usage.total / (1024**3), 2),
                "used_gb": round(usage.used / (1024**3), 2),
                "free_gb": round(usage.free / (1024**3), 2),
                "percent": round((usage.used / usage.total) * 100, 2),
            })
        except PermissionError:
            continue
    return disks

def get_network_info() -> Dict[str, Any]:
    """네트워크 정보 수집"""
    try:
        net_io = psutil.net_io_counters()
        
        # 연결 수는 권한 문제로 실패할 수 있으므로 별도 처리
        try:
            net_connections = len(psutil.net_connections())
        except:
            net_connections = "권한 부족으로 확인 불가"
        
        return {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv,
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv,
            "active_connections": net_connections,
        }
    except Exception as e:
        return {"error": f"네트워크 정보를 가져올 수 없습니다: {str(e)}"}

def get_processes_info() -> List[Dict[str, Any]]:
    """실행 중인 프로세스 정보 (상위 10개)"""
    processes = []
    try:
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                proc_info = proc.info
                # None 값 처리
                cpu_percent = proc_info.get('cpu_percent', 0) or 0
                memory_percent = proc_info.get('memory_percent', 0) or 0
                
                if cpu_percent > 0 or memory_percent > 0:
                    processes.append({
                        'pid': proc_info.get('pid'),
                        'name': proc_info.get('name'),
                        'cpu_percent': cpu_percent,
                        'memory_percent': memory_percent
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # CPU 사용률 기준으로 정렬하고 상위 10개만 반환
        processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
        return processes[:10]
    except Exception as e:
        return [{"error": f"프로세스 정보를 가져올 수 없습니다: {str(e)}"}]

def get_battery_info() -> Optional[Dict[str, Any]]:
    """배터리 정보 (노트북인 경우)"""
    try:
        battery = psutil.sensors_battery()
        if battery:
            return {
                "percent": battery.percent,
                "secsleft": battery.secsleft,
                "power_plugged": battery.power_plugged,
            }
    except Exception as e:
        # 배터리 정보를 가져올 수 없는 경우 (데스크톱 등)
        return {"error": f"배터리 정보를 가져올 수 없습니다: {str(e)}"}
    return None

def get_all_info() -> Dict[str, Any]:
    """모든 PC 정보를 한 번에 수집"""
    return {
        "timestamp": datetime.now().isoformat(),
        "system": get_system_info(),
        "cpu": get_cpu_info(),
        "memory": get_memory_info(),
        "disks": get_disk_info(),
        "network": get_network_info(),
        "processes": get_processes_info(),
        "battery": get_battery_info(),
    }

def print_usage():
    """사용법 출력"""
    print("PC Information Server")
    print("=" * 50)
    print("사용 가능한 명령어:")
    print("  system    - 시스템 기본 정보")
    print("  cpu       - CPU 정보")
    print("  memory    - 메모리 정보")
    print("  disk      - 디스크 정보")
    print("  network   - 네트워크 정보")
    print("  processes - 프로세스 정보")
    print("  battery   - 배터리 정보")
    print("  all       - 모든 정보")
    print("  help      - 이 도움말 표시")
    print("=" * 50)

def main():
    """메인 함수"""
    if len(sys.argv) < 2:
        print_usage()
        return
    
    command = sys.argv[1].lower()
    
    try:
        if command == "system":
            result = get_system_info()
        elif command == "cpu":
            result = get_cpu_info()
        elif command == "memory":
            result = get_memory_info()
        elif command == "disk":
            result = get_disk_info()
        elif command == "network":
            result = get_network_info()
        elif command == "processes":
            result = get_processes_info()
        elif command == "battery":
            result = get_battery_info()
        elif command == "all":
            result = get_all_info()
        elif command == "help":
            print_usage()
            return
        else:
            print(f"알 수 없는 명령어: {command}")
            print_usage()
            return
        
        print(json.dumps(result, indent=2, ensure_ascii=False))
    
    except Exception as e:
        print(f"오류 발생: {str(e)}")

if __name__ == "__main__":
    main()
