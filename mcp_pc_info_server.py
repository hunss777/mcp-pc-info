#!/usr/bin/env python3
"""
MCP PC Information Server
Claude Desktop에서 PC 정보에 접근할 수 있는 MCP 서버
"""

import asyncio
import json
import platform
import psutil
import subprocess
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    Tool,
    TextContent,
)

# MCP 서버 인스턴스 생성
server = Server("pc-info-server")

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
    net_io = psutil.net_io_counters()
    net_connections = len(psutil.net_connections())
    
    return {
        "bytes_sent": net_io.bytes_sent,
        "bytes_recv": net_io.bytes_recv,
        "packets_sent": net_io.packets_sent,
        "packets_recv": net_io.packets_recv,
        "active_connections": net_connections,
    }

def get_processes_info() -> List[Dict[str, Any]]:
    """실행 중인 프로세스 정보 (상위 10개)"""
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            proc_info = proc.info
            if proc_info['cpu_percent'] > 0 or proc_info['memory_percent'] > 0:
                processes.append(proc_info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    # CPU 사용률 기준으로 정렬하고 상위 10개만 반환
    processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
    return processes[:10]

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
    except:
        pass
    return None

@server.list_tools()
async def handle_list_tools() -> ListToolsResult:
    """사용 가능한 도구 목록 반환"""
    return ListToolsResult(
        tools=[
            Tool(
                name="get_system_info",
                description="시스템 기본 정보 (OS, 아키텍처, 호스트명 등)를 가져옵니다",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="get_cpu_info",
                description="CPU 정보 (코어 수, 사용률, 주파수 등)를 가져옵니다",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="get_memory_info",
                description="메모리 정보 (총/사용/가용 메모리, 스왑 등)를 가져옵니다",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="get_disk_info",
                description="디스크 정보 (마운트 포인트, 용량, 사용률 등)를 가져옵니다",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="get_network_info",
                description="네트워크 정보 (송수신 바이트, 패킷, 연결 수 등)를 가져옵니다",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="get_processes_info",
                description="실행 중인 프로세스 정보 (상위 10개)를 가져옵니다",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="get_battery_info",
                description="배터리 정보 (노트북인 경우)를 가져옵니다",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
            Tool(
                name="get_all_info",
                description="모든 PC 정보를 한 번에 가져옵니다",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            ),
        ]
    )

@server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> CallToolResult:
    """도구 호출 처리"""
    try:
        if name == "get_system_info":
            result = get_system_info()
        elif name == "get_cpu_info":
            result = get_cpu_info()
        elif name == "get_memory_info":
            result = get_memory_info()
        elif name == "get_disk_info":
            result = get_disk_info()
        elif name == "get_network_info":
            result = get_network_info()
        elif name == "get_processes_info":
            result = get_processes_info()
        elif name == "get_battery_info":
            result = get_battery_info()
        elif name == "get_all_info":
            result = {
                "timestamp": datetime.now().isoformat(),
                "system": get_system_info(),
                "cpu": get_cpu_info(),
                "memory": get_memory_info(),
                "disks": get_disk_info(),
                "network": get_network_info(),
                "processes": get_processes_info(),
                "battery": get_battery_info(),
            }
        else:
            return CallToolResult(
                content=[TextContent(type="text", text=f"알 수 없는 도구: {name}")]
            )
        
        return CallToolResult(
            content=[TextContent(type="text", text=json.dumps(result, indent=2, ensure_ascii=False))]
        )
    
    except Exception as e:
        return CallToolResult(
            content=[TextContent(type="text", text=f"오류 발생: {str(e)}")]
        )

async def main():
    """MCP 서버 실행"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="pc-info-server",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=None,
                    experimental_capabilities=None,
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())
