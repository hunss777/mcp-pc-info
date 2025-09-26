#!/usr/bin/env python3
"""
Real MCP PC Information Server
Claude Desktop에서 사용할 수 있는 진짜 MCP 서버
"""

import asyncio
import json
import platform
import psutil
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional

# MCP 프로토콜을 위한 간단한 구현
class MCPServer:
    def __init__(self):
        self.tools = {
            "get_system_info": {
                "name": "get_system_info",
                "description": "시스템 기본 정보를 가져옵니다",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "get_cpu_info": {
                "name": "get_cpu_info", 
                "description": "CPU 정보를 가져옵니다",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "get_memory_info": {
                "name": "get_memory_info",
                "description": "메모리 정보를 가져옵니다", 
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "get_disk_info": {
                "name": "get_disk_info",
                "description": "디스크 정보를 가져옵니다",
                "inputSchema": {
                    "type": "object", 
                    "properties": {}
                }
            },
            "get_network_info": {
                "name": "get_network_info",
                "description": "네트워크 정보를 가져옵니다",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "get_processes_info": {
                "name": "get_processes_info",
                "description": "프로세스 정보를 가져옵니다",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "get_battery_info": {
                "name": "get_battery_info", 
                "description": "배터리 정보를 가져옵니다",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            },
            "get_all_info": {
                "name": "get_all_info",
                "description": "모든 PC 정보를 가져옵니다",
                "inputSchema": {
                    "type": "object",
                    "properties": {}
                }
            }
        }

    def get_system_info(self) -> Dict[str, Any]:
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

    def get_cpu_info(self) -> Dict[str, Any]:
        """CPU 정보 수집"""
        return {
            "cpu_count_physical": psutil.cpu_count(logical=False),
            "cpu_count_logical": psutil.cpu_count(logical=True),
            "cpu_freq": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None,
            "cpu_percent": psutil.cpu_percent(interval=1),
            "cpu_per_core": psutil.cpu_percent(interval=1, percpu=True),
        }

    def get_memory_info(self) -> Dict[str, Any]:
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

    def get_disk_info(self) -> List[Dict[str, Any]]:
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

    def get_network_info(self) -> Dict[str, Any]:
        """네트워크 정보 수집"""
        try:
            net_io = psutil.net_io_counters()
            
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

    def get_processes_info(self) -> List[Dict[str, Any]]:
        """실행 중인 프로세스 정보 (상위 10개)"""
        processes = []
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    proc_info = proc.info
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
            
            processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
            return processes[:10]
        except Exception as e:
            return [{"error": f"프로세스 정보를 가져올 수 없습니다: {str(e)}"}]

    def get_battery_info(self) -> Optional[Dict[str, Any]]:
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
            return {"error": f"배터리 정보를 가져올 수 없습니다: {str(e)}"}
        return None

    def get_all_info(self) -> Dict[str, Any]:
        """모든 PC 정보를 한 번에 수집"""
        return {
            "timestamp": datetime.now().isoformat(),
            "system": self.get_system_info(),
            "cpu": self.get_cpu_info(),
            "memory": self.get_memory_info(),
            "disks": self.get_disk_info(),
            "network": self.get_network_info(),
            "processes": self.get_processes_info(),
            "battery": self.get_battery_info(),
        }

    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """MCP 요청 처리"""
        method = request.get("method")
        params = request.get("params", {})
        request_id = request.get("id")
        
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {
                        "tools": {}
                    },
                    "serverInfo": {
                        "name": "pc-info-server",
                        "version": "1.0.0"
                    }
                }
            }
        
        elif method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "tools": list(self.tools.values())
                }
            }
        
        elif method == "notifications/initialized":
            # 초기화 완료 알림 - 빈 응답 반환
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {}
            }
        
        elif method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            
            try:
                if tool_name == "get_system_info":
                    result = self.get_system_info()
                elif tool_name == "get_cpu_info":
                    result = self.get_cpu_info()
                elif tool_name == "get_memory_info":
                    result = self.get_memory_info()
                elif tool_name == "get_disk_info":
                    result = self.get_disk_info()
                elif tool_name == "get_network_info":
                    result = self.get_network_info()
                elif tool_name == "get_processes_info":
                    result = self.get_processes_info()
                elif tool_name == "get_battery_info":
                    result = self.get_battery_info()
                elif tool_name == "get_all_info":
                    result = self.get_all_info()
                else:
                    result = {"error": f"알 수 없는 도구: {tool_name}"}
                
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(result, indent=2, ensure_ascii=False)
                            }
                        ]
                    }
                }
            except Exception as e:
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32603,
                        "message": f"내부 오류: {str(e)}"
                    }
                }
        
        else:
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {
                    "code": -32601,
                    "message": f"알 수 없는 메서드: {method}"
                }
            }

    async def run(self):
        """MCP 서버 실행"""
        print("MCP PC Info Server starting...", file=sys.stderr)
        
        while True:
            try:
                line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
                if not line:
                    break
                
                request = json.loads(line.strip())
                response = await self.handle_request(request)
                if response is not None:
                    print(json.dumps(response, ensure_ascii=False))
                    sys.stdout.flush()
                
            except json.JSONDecodeError as e:
                print(f"JSON 파싱 오류: {e}", file=sys.stderr)
            except Exception as e:
                print(f"오류 발생: {e}", file=sys.stderr)

if __name__ == "__main__":
    server = MCPServer()
    asyncio.run(server.run())
