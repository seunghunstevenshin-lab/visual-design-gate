#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import json
import sys

def extract_mermaid(markdown_path):
    """마크다운 파일에서 첫 번째 Mermaid 다이어그램 블록을 추출합니다."""
    if not os.path.exists(markdown_path):
        print(f"🚨 에러: 마크다운 파일이 존재하지 않습니다: {markdown_path}")
        return ""
    
    with open(markdown_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # ```mermaid ... ``` 패턴 추출
    pattern = re.compile(r'```mermaid\s*\n(.*?)\n```', re.DOTALL)
    match = pattern.search(content)
    if match:
        return match.group(1).strip()
    
    # ```text (mermaid) ... ``` 같은 패턴도 대비
    pattern_alt = re.compile(r'```text\s*\(mermaid\)\s*\n(.*?)\n```', re.DOTALL)
    match_alt = pattern_alt.search(content)
    if match_alt:
        return match_alt.group(1).strip()
        
    print(f"⚠️ 경고: {markdown_path}에서 Mermaid 블록을 찾지 못했습니다.")
    return ""

def load_json_file(file_path, default_val):
    """JSON 파일을 로드하거나 없으면 기본값을 반환합니다."""
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception as e:
            print(f"⚠️ 경고: {file_path} 읽기 실패 - {e}")
    return json.dumps(default_val, ensure_ascii=False)

def main():
    if len(sys.argv) < 2:
        print("사용법: python generate_stm.py [설계마크다운_경로] [프로젝트명] [프로젝트설명]")
        print("예시: python generate_stm.py ../설계문서.md 'My Project' '프로젝트 상태 전이 시뮬레이션'")
        sys.exit(1)
        
    md_path = sys.argv[1]
    project_name = sys.argv[2] if len(sys.argv) > 2 else "New Project"
    project_desc = sys.argv[3] if len(sys.argv) > 3 else "화면 및 상태 전환 시뮬레이션"
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    # 템플릿 경로 설정
    template_path = os.path.join(project_root, 'templates', 'STM_Viewer_template.html')
    if not os.path.exists(template_path):
        # 로컬 빌드 실패 시 부모/자식 폴더 탐색 백업
        template_path = os.path.join(script_dir, '..', 'templates', 'STM_Viewer_template.html')
        
    if not os.path.exists(template_path):
        print(f"🚨 에러: 템플릿 파일을 찾을 수 없습니다: {template_path}")
        sys.exit(1)
        
    # 데이터 파일 경로 설정 (동일 폴더 내 scenarios.json / files.json 탐색)
    scenarios_path = os.path.join(os.path.dirname(md_path), 'scenarios.json')
    files_path = os.path.join(os.path.dirname(md_path), 'files.json')
    
    # 1. Mermaid 추출
    diagram_content = extract_mermaid(md_path)
    if not diagram_content:
        diagram_content = "graph TD\n    A[시작] --> B[기획안에 mermaid 다이어그램을 그려주세요]"
        
    # 2. JSON 데이터 로드
    scenarios_json = load_json_file(scenarios_path, [])
    files_json = load_json_file(files_path, {})
    
    # 3. 템플릿 읽기
    with open(template_path, 'r', encoding='utf-8') as f:
        html_template = f.read()
        
    # 4. 치환
    html_output = html_template \
        .replace("[[PROJECT_NAME]]", project_name) \
        .replace("[[PROJECT_DESCRIPTION]]", project_desc) \
        .replace("{{DIAGRAM_CONTENT}}", diagram_content) \
        .replace("{{SCENARIOS_JSON}}", scenarios_json) \
        .replace("{{FILES_JSON}}", files_json)
        
    # 5. 결과 파일 쓰기 (마크다운 폴더와 동일 위치에 STM_Viewer.html 생성)
    output_dir = os.path.dirname(os.path.abspath(md_path))
    output_path = os.path.join(output_dir, 'STM_Viewer.html')
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_output)
        
    print(f"🎉 성공: 화면 전환 구조도 뷰어가 생성되었습니다!")
    print(f"👉 생성 경로: {output_path}")

if __name__ == '__main__':
    main()
