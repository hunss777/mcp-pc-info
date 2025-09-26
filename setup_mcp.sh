#!/bin/bash

echo "MCP PC Info Server 설정을 시작합니다..."

# Python 가상환경 생성 (선택사항)
echo "Python 가상환경을 생성합니다..."
python3 -m venv mcp_env
source mcp_env/bin/activate

# 필요한 패키지 설치
echo "필요한 패키지를 설치합니다..."
pip install -r requirements.txt

# MCP 서버 실행 권한 부여
chmod +x mcp_pc_info_server.py

echo "설정이 완료되었습니다!"
echo ""
echo "Claude Desktop 설정 방법:"
echo "1. Claude Desktop을 열고 설정으로 이동"
echo "2. 'Add server' 클릭"
echo "3. 다음 정보 입력:"
echo "   - Name: PC Info Server"
echo "   - Command: python3"
echo "   - Args: /Users/hunss/Documents/Dev/Dev/test/mcp_pc_info_server.py"
echo "   - Working Directory: /Users/hunss/Documents/Dev/Dev/test"
echo ""
echo "또는 claude_desktop_config.json 파일을 Claude Desktop 설정 폴더에 복사하세요."
echo ""
echo "테스트 실행:"
echo "python3 mcp_pc_info_server.py"
