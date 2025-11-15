#!/usr/bin/env python3
"""
GitHub Release 创建脚本

使用说明：
1. 确保已安装 gh 命令行工具 (GitHub CLI)
2. 运行: python create_release.py
"""

import os
import subprocess
import sys

def run_command(command, description=""):
    """运行命令并处理结果"""
    print(f"执行: {description}")
    print(f"命令: {command}")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0:
            print("✅ 成功")
            if result.stdout:
                print(result.stdout)
            return True
        else:
            print("❌ 失败")
            if result.stderr:
                print(f"错误: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 异常: {e}")
        return False

def create_github_release():
    """创建GitHub Release"""
    
    # 检查当前目录
    if not os.path.exists("dist/convertTools.exe"):
        print("❌ 错误: 未找到 dist/convertTools.exe 文件")
        print("请先运行 build_exe.bat 生成exe文件")
        return False
    
    # 获取最新commit hash
    print("获取最新commit信息...")
    result = subprocess.run("git rev-parse HEAD", shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print("❌ 无法获取commit信息")
        return False
    
    commit_hash = result.stdout.strip()
    tag_name = "v1.0.0"
    
    print(f"准备创建 Release:")
    print(f"  标签: {tag_name}")
    print(f"  目标: {commit_hash}")
    
    # 创建标签
    if not run_command(f'git tag {tag_name} {commit_hash}', "创建Git标签"):
        return False
    
    # 推送标签到远程仓库
    if not run_command('git push origin --tags', "推送标签到远程仓库"):
        print("⚠️  标签推送失败，可能没有配置远程仓库")
    
    # 检查是否安装了GitHub CLI
    if not run_command('gh --version', "检查GitHub CLI"):
        print("❌ 未找到GitHub CLI (gh)")
        print("请安装GitHub CLI: https://cli.github.com/")
        print("\n或者手动创建Release:")
        print(f"1. 访问 https://github.com/yourusername/FileConverter/releases/new")
        print(f"2. 选择标签 {tag_name}")
        print(f"3. 上传 dist/convertTools.exe 文件")
        print(f"4. 复制 RELEASE_NOTES.md 内容作为描述")
        return False
    
    # 创建Release
    release_title = "FileConverter v1.0.0"
    release_notes_file = "RELEASE_NOTES.md"
    
    if not os.path.exists(release_notes_file):
        print(f"❌ 未找到 {release_notes_file} 文件")
        return False
    
    # 读取发布说明
    with open(release_notes_file, 'r', encoding='utf-8') as f:
        release_notes = f.read()
    
    # 创建release命令
    create_release_cmd = f'''gh release create {tag_name} dist/convertTools.exe --title "{release_title}" --notes "{release_notes}"'''
    
    if not run_command(create_release_cmd, "创建GitHub Release"):
        return False
    
    print("\n🎉 Release创建成功！")
    print(f"请访问: https://github.com/yourusername/FileConverter/releases/tag/{tag_name}")
    
    return True

def main():
    """主函数"""
    print("=== FileConverter GitHub Release 创建工具 ===\n")
    
    # 确认操作
    response = input("是否继续创建GitHub Release? (y/N): ")
    if response.lower() not in ['y', 'yes']:
        print("操作已取消")
        return
    
    # 创建release
    success = create_github_release()
    
    if success:
        print("\n✅ 所有操作完成！")
    else:
        print("\n❌ 操作失败，请检查错误信息")
        sys.exit(1)

if __name__ == "__main__":
    main()