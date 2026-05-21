import os
import sys
import shutil
import subprocess
import json
import re

# Resolve paths dynamically
LOCAL_APP_DIR = os.path.expandvars(r'%LOCALAPPDATA%\Programs\antigravity')
RESOURCES_DIR = os.path.join(LOCAL_APP_DIR, 'resources')
ASAR_PATH = os.path.join(RESOURCES_DIR, 'app.asar')
BACKUP_PATH = os.path.join(RESOURCES_DIR, 'app.asar.bak')

# Temporary build directories inside the workspace scratch folder
SCRATCH_DIR = os.path.dirname(os.path.abspath(__file__))
TEMP_EXTRACT_DIR = os.path.join(SCRATCH_DIR, 'temp_extracted_asar')

def check_process_running():
    """Checks if Antigravity is running."""
    try:
        output = subprocess.check_output('tasklist', shell=True, text=True)
        running = []
        if 'Antigravity.exe' in output:
            running.append('Antigravity.exe')
        return running
    except Exception as e:
        print(f"[!] Warning: Could not verify running processes: {e}")
        return []

def rollback():
    """Restores the original app.asar from backup."""
    if not os.path.exists(BACKUP_PATH):
        print("[-] Error: No backup file (app.asar.bak) found to restore.")
        return False
    
    running = check_process_running()
    if running:
        print(f"[-] Error: Cannot rollback. The following processes are running: {', '.join(running)}")
        print("    Please close the Antigravity application first.")
        return False
    
    try:
        shutil.copy2(BACKUP_PATH, ASAR_PATH)
        print("[+] Success: Successfully rolled back to the original English version!")
        return True
    except Exception as e:
        print(f"[-] Error: Failed to restore backup: {e}")
        return False

def translate_files():
    """Modifies the extracted JS/HTML files for Chinese translation."""
    print("[*] Modifying application scripts...")
    
    # 1. Translate menu.js
    menu_js_path = os.path.join(TEMP_EXTRACT_DIR, 'dist', 'menu.js')
    if os.path.exists(menu_js_path):
        with open(menu_js_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Add recursive menu translation helper
        menu_translator_code = """
function translateMenu(menu) {
    if (!menu || !menu.items) return;
    const dict = {
        'File': '文件',
        'Edit': '编辑',
        'Selection': '选择',
        'View': '视图',
        'Go': '转到',
        'Window': '窗口',
        'Help': '帮助',
        'New Window': '新建窗口',
        'Check for Updates': '检查更新',
        'Checking for Updates...': '正在检查更新...',
        'Downloading Update...': '正在下载更新...',
        'Restart to Update': '重启以应用更新',
        'Docs': '官方文档',
        'Toggle Developer Tools': '切换开发者工具',
        'Undo': '撤销',
        'Redo': '重做',
        'Cut': '剪切',
        'Copy': '复制',
        'Paste': '粘贴',
        'Paste and Match Style': '粘贴并匹配样式',
        'Delete': '删除',
        'Select All': '全选',
        'Speech': '语音',
        'Start Speaking': '开始朗读',
        'Stop Speaking': '停止朗读',
        'Minimize': '最小化',
        'Close': '关闭',
        'Bring All to Front': '前置全部窗口',
        'Quit Antigravity': '退出 Antigravity',
        'Services': '服务',
        'Hide Antigravity': '隐藏 Antigravity',
        'Hide Others': '隐藏其他',
        'Show All': '显示全部',
        'Force Reload': '强制重新加载',
        'Toggle Full Screen': '切换全屏',
        'Actual Size': '实际大小',
        'Zoom In': '放大',
        'Zoom Out': '缩小',
        'About Antigravity': '关于 Antigravity',
    };
    for (const item of menu.items) {
        if (item.label && dict[item.label]) {
            item.label = dict[item.label];
        }
        if (item.submenu) {
            translateMenu(item.submenu);
        }
    }
}
"""
        # Append helper function to menu.js if not already present
        if "function translateMenu" not in content:
            content += menu_translator_code
            
        # Hook it before Menu.setApplicationMenu
        target_set = "electron_1.Menu.setApplicationMenu(menu);"
        replacement_set = "translateMenu(menu);\n    electron_1.Menu.setApplicationMenu(menu);"
        content = content.replace(target_set, replacement_set)
        
        # Robust menu finder for multiple locales
        target_find = "const submenuItem = appMenu.items.find((item) => item.label === submenuLabel);"
        replacement_find = """const labels = [submenuLabel];
    if (submenuLabel === 'File') labels.push('文件');
    if (submenuLabel === 'Help') labels.push('帮助');
    const submenuItem = appMenu.items.find((item) => labels.includes(item.label));"""
        content = content.replace(target_find, replacement_find)
        
        with open(menu_js_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("    [+] Translated Main Menus (menu.js)")
    
    # 2. Translate wizardHtml.js (Onboarding)
    wizard_js_path = os.path.join(TEMP_EXTRACT_DIR, 'dist', 'ideInstall', 'wizardHtml.js')
    if os.path.exists(wizard_js_path):
        with open(wizard_js_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        content = content.replace("<title>Welcome to Antigravity</title>", "<title>欢迎使用 Antigravity</title>")
        content = content.replace("<h1>Welcome to the new Antigravity!</h1>", "<h1>欢迎使用全新 Antigravity！</h1>")
        content = content.replace("Setting up…", "正在设置...")
        
        english_desc = "Antigravity has been redesigned to put agents first with new capabilities. If you'd still like a code editor, you can download it as a separate app named <b>Antigravity IDE</b>."
        chinese_desc = "Antigravity 经过全新设计，以智能体（Agent）为核心，提供强大的全新协作能力。如果您仍然希望使用代码编辑器，可以将其作为独立应用下载，名称为 <b>Antigravity IDE</b>。"
        content = content.replace(english_desc, chinese_desc)
        
        content = content.replace("Download the Antigravity IDE", "下载 Antigravity IDE")
        content = content.replace("Explore the new Antigravity", "探索全新 Antigravity")
        
        with open(wizard_js_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("    [+] Translated Onboarding Wizard (wizardHtml.js)")

    # 3. Translate tray.js
    tray_js_path = os.path.join(TEMP_EXTRACT_DIR, 'dist', 'tray.js')
    if os.path.exists(tray_js_path):
        with open(tray_js_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Replace count item label updates with Chinese
        content = re.sub(
            r'countItem\.label\s*=.*?(?=\s*tray\.setContextMenu)',
            r"countItem.label = count > 0 ? `${count} 个智能体正在运行` : '没有正在运行的智能体';",
            content,
            flags=re.DOTALL
        )
        
        with open(tray_js_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("    [+] Translated System Tray (tray.js)")

    # 4. Translate main.js
    main_js_path = os.path.join(TEMP_EXTRACT_DIR, 'dist', 'main.js')
    if os.path.exists(main_js_path):
        with open(main_js_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Translate initial tray list
        content = content.replace("label: 'No agents running'", "label: '没有正在运行的智能体'")
        content = content.replace("label: `Open ${electron_1.app.getName()}`", "label: `打开 ${electron_1.app.getName()}`")
        content = content.replace("label: 'Quit'", "label: '退出'")
        
        # Translate quit confirmation options
        content = content.replace("buttons: ['Cancel', 'Quit']", "buttons: ['取消', '退出']")
        content = content.replace("title: 'Confirm Quit'", "title: '确认退出'")
        content = content.replace("message: 'Are you sure you want to quit?'", "message: '您确定要退出吗？'")
        content = content.replace("detail: 'There may be agents or background tasks running.'", "detail: '可能仍有智能体或后台任务在运行。'")
        
        with open(main_js_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("    [+] Translated Main App (main.js)")

    # 5. Translate updater.js
    updater_js_path = os.path.join(TEMP_EXTRACT_DIR, 'dist', 'updater.js')
    if os.path.exists(updater_js_path):
        with open(updater_js_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Translate update menu enums
        content = content.replace('MenuUpdateStep["CheckForUpdates"] = "Check for Updates";', 'MenuUpdateStep["CheckForUpdates"] = "检查更新";')
        content = content.replace('MenuUpdateStep["CheckingForUpdates"] = "Checking for Updates...";', 'MenuUpdateStep["CheckingForUpdates"] = "正在检查更新...";')
        content = content.replace('MenuUpdateStep["DownloadingUpdate"] = "Downloading Update...";', 'MenuUpdateStep["DownloadingUpdate"] = "正在下载更新...";')
        content = content.replace('MenuUpdateStep["RestartToUpdate"] = "Restart to Update";', 'MenuUpdateStep["RestartToUpdate"] = "重启以应用更新";')
        
        # Translate popup message box
        content = content.replace("title: 'Check for Updates'", "title: '检查更新'")
        content = content.replace("message: 'No updates available'", "message: '当前已是最新版本，无可用更新。'")
        content = content.replace("buttons: ['OK']", "buttons: ['确定']")
        
        with open(updater_js_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("    [+] Translated Auto Updater (updater.js)")
        
    # 6. Inject translation observer into preload.js
    preload_js_path = os.path.join(TEMP_EXTRACT_DIR, 'dist', 'preload.js')
    if os.path.exists(preload_js_path):
        with open(preload_js_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        injection = r"""
// --- Antigravity Chinese Translation Injection ---
(function() {
  console.log("[Antigravity Translator] Preload injected and running!");
  const dictionary = {
    "AI Credits": "AI 额度",
    "AI coding agents are known to have certain security risks, including autonomous code execution, data exfiltration, prompt injection and supply chain risks. Ensure that you monitor and verify all actions taken by the agent.": "AI 编码智能体存在一定的安全风险，包括自主代码执行、数据外泄、提示词注入和供应链风险。请确保监控并验证智能体采取的所有操作。",
    "API Key": "API 密钥",
    "API Key verified successfully": "API 密钥验证成功",
    "Account": "账号",
    "Action": "操作",
    "Active Workspace": "当前工作区",
    "Active subagents": "活动中的子智能体",
    "Add": "添加",
    "Add MCP +": "添加 MCP +",
    "Add more files": "添加更多文件",
    "Advanced Command Access": "高级命令访问",
    "Advanced Settings": "高级设置",
    "Advanced Web Access": "高级网页访问",
    "Agent Auto-Fix Lints": "智能体自动修复 Lints",
    "Agent Behavior": "智能体行为",
    "Agent Host Address": "智能体主机地址",
    "Agent Non-Workspace File Access": "智能体非工作区文件访问",
    "Agent Settings": "智能体设置",
    "Agent Team": "智能体团队",
    "Agent cannot modify files outside of the workspace in strict mode.": "在严格模式下，智能体无法修改工作区之外的文件。",
    "Agent security mode": "智能体安全模式",
    "Agent settings and permissions for conversations outside of projects.": "项目之外对话的智能体设置和权限。",
    "Agent system prompt": "智能体系统提示",
    "Agent will always ask to review in strict mode.": "在严格模式下，智能体将始终要求进行审查。",
    "Agents have full access to your machine and external resources.": "智能体对您的机器和外部资源拥有完全访问权限。",
    "Agents run in a secure sandbox that restricts access to external resources outside of your trusted folders.": "智能体在安全的沙箱中运行，该沙箱限制对受信任文件夹外部资源的访问。",
    "All files": "所有文件",
    "Allow": "允许",
    "Allow Agent to view and edit files outside of the current workspace automatically. Use with caution: this provides the Agent access to additional potentially-relevant information, but also allows the Agent to access credential files, secrets, and other files outside of the workspace that could be targeted in prompt injection attacks or other exploits by malicious actors.": "允许智能体自动查看和编辑当前工作区以外的文件。谨慎使用：这可以为智能体提供访问其他潜在相关信息的权限，但也允许智能体访问工作区以外的凭据文件、机密文件和其他可能在恶意行动者的提示词注入攻击或其他漏洞利用中被针对的文件。",
    "Allow Tab to view and edit the files in .gitignore. Use with caution if your .gitignore lists files containing credentials, secrets, or other sensitive information.": "允许 Tab 键查看和编辑 .gitignore 文件。如果您的 .gitignore 中列出了包含凭据、机密或其他敏感信息的文件，请谨慎启用此选项。",
    "Allow full browser script execution without prompting.": "允许在不提示的情况下完全执行浏览器脚本。",
    "Allow once": "允许一次",
    "Allow/deny agent command execution outside the sandbox.": "允许/拒绝智能体在沙箱外执行命令。",
    "Allow/deny agent read access to specific URLs or domains.": "允许/拒绝智能体对特定 URL 或域名的读取访问。",
    "Allow/deny agent read access to specific files or directories.": "允许/拒绝智能体对特定文件或目录的读取访问。",
    "Allow/deny agent write access to specific files or directories.": "允许/拒绝智能体对特定文件或目录的写入访问。",
    "Allow/deny specific terminal commands.": "允许/拒绝特定的终端命令。",
    "Allowed": "已允许",
    "Allows the agent to access files outside of your current workspace.": "允许智能体访问当前工作区以外的文件。",
    "Always Allow": "总是允许",
    "Always Deny": "总是拒绝",
    "Always allow for this workspace": "在此工作区中总是允许",
    "Always deny for this workspace": "在此工作区中总是拒绝",
    "An error occurred while submitting your feedback. Please try again.": "提交反馈时出错。请重试。",
    "Any error messages seen when trying to log in": "登录时遇到的任何错误消息",
    "App": "应用",
    "Appearance": "外观",
    "Application Settings": "应用设置",
    "Apply": "应用",
    "Approved by User": "用户已批准",
    "Are you sure you want to allow it?": "您确定要允许它运行吗？",
    "Are you sure?": "您确定吗？",
    "Arguments": "参数",
    "Artifact Review Policy": "制品审查策略",
    "Ask": "询问",
    "Ask a question": "提问",
    "Ask a question...": "输入您的问题...",
    "Ask anything, @ to mention, / for actions": "向我提问，输入 @ 提及，输入 / 触发操作",
    "Attaching logs requires an email address": "附加日志需要填写电子邮件地址",
    "Auto-Open Edited Files": "自动打开编辑过的文件",
    "Automation": "自动化",
    "Awaiting User Approval": "等待用户批准",
    "Back": "上一步",
    "Background Tasks": "后台任务",
    "Background task": "后台任务",
    "Block all browser JavaScript execution.": "阻止所有浏览器 JavaScript 执行。",
    "Branch": "分支",
    "Browser": "浏览器",
    "Browser Javascript Execution Policy": "浏览器 JavaScript 执行策略",
    "Browser Settings": "浏览器设置",
    "Build With Google Plugins": "使用 Google 插件构建",
    "By using this app, you agree to its": "使用此应用即表示您同意其",
    "Bypass": "绕过",
    "Bypass List": "绕过列表",
    "Bypass list": "绕过列表",
    "Cancel": "取消",
    "Cancelled": "已取消",
    "Chat": "对话",
    "Check Updates": "检查更新",
    "Check for Updates": "检查更新",
    "Checking for updates...": "正在检查更新...",
    "Chinese version": "中文版",
    "Choose folder": "选择文件夹",
    "Chrome Binary Path": "Chrome 浏览器二进制文件路径",
    "Clear": "清除",
    "Clear all chats": "清除所有对话",
    "Close": "关闭",
    "Command": "命令",
    "Command Palette": "命令面板",
    "Command failed to start": "命令启动失败",
    "Command finished with exit code": "命令已完成，退出码为",
    "Command killed": "命令已被终止",
    "Commands Outside Sandbox": "沙箱外命令",
    "Commands the agent can run outside the sandbox in this workspace.": "智能体在此工作区中可以在沙箱外运行的命令。",
    "Commands the agent can run outside the sandbox.": "智能体可以在沙箱外运行的命令。",
    "Completed": "已完成",
    "Configure allowed Model Context Protocol tools.": "配置允许的模型上下文协议 (MCP) 工具。",
    "Configure allowed and denied URLs for reading.": "配置允许和拒绝访问的网络链接。",
    "Configure allowed and denied paths for file reads and writes.": "配置允许和拒绝的读写文件路径。",
    "Configure allowed commands outside the sandbox.": "配置允许在沙箱外部执行的命令。",
    "Configure allowed terminal commands.": "配置允许执行的终端命令。",
    "Configure default behaviors, skills, and MCP servers.": "配置默认行为、技能和 MCP 服务器。",
    "Configure external tools via Model Context Protocol.": "通过模型上下文协议 (MCP) 配置外部工具。",
    "Configure global allowed and denied resource permissions.": "配置全局允许和拒绝的资源权限。",
    "Configure permissions": "配置权限",
    "Configures how the agent tries to access files outside of its working folders.": "配置智能体如何尝试访问其工作文件夹之外的文件。",
    "Confirm": "确认",
    "Confirm Quit": "确认退出",
    "Confirm clear": "确认清除",
    "Controls whether terminal commands require your approval before running.": "控制终端命令在运行前是否需要您的批准。",
    "Controls whether terminal commands require your approval before running.  Note: A change to this setting will only apply to new messages sent to Agent. In-progress responses will use the previous setting value.": "控制终端命令在运行前是否需要您的批准。注意：对该设置的更改仅适用于向智能体发送的新消息。正在进行的响应将使用之前的设置值。",
    "Controls whether the agent can run custom JavaScript to automate complex browser actions.": "控制智能体是否可以运行自定义 JavaScript 以自动执行复杂的浏览器操作。",
    "Conversation History": "对话历史",
    "Conversations": "会话",
    "Copied!": "已复制！",
    "Create": "创建",
    "Create Project": "创建项目",
    "Create Subagent": "创建子智能体",
    "Custom Model": "自定义模型",
    "Custom Model Name": "自定义模型名称",
    "Custom Model Provider": "自定义模型提供商",
    "Custom models are only supported on Linux machines.": "自定义模型仅在 Linux 系统上受支持。",
    "Customizations": "自定义",
    "Dark": "深色",
    "Default Model": "默认模型",
    "Default model for new conversations": "新会话的默认模型",
    "Define Subagent": "定义子智能体",
    "Delete": "删除",
    "Denied": "已拒绝",
    "Deny": "拒绝",
    "Deny once": "拒绝一次",
    "Describe the bug you encountered...": "描述您遇到的错误...",
    "Describe the feature you would like to see...": "描述您希望看到的功能...",
    "Describe your auth or billing issue...": "描述您的身份验证或账单问题...",
    "Developer Tools": "开发者工具",
    "Display and preserve intermediate thinking steps": "显示并保留中间思考步骤",
    "Documentation": "文档",
    "Done": "完成",
    "Edge Label Placement": "边缘标签放置",
    "Edit": "编辑",
    "Edit project name": "编辑项目名称",
    "Email": "电子邮件",
    "Enable Browser": "启用浏览器",
    "Enable Browser Tools": "启用浏览器工具",
    "Enable Remote Control": "启用远程控制",
    "Enable Shell Integration": "启用 Shell 集成",
    "Enable Telemetry": "启用遥测",
    "Enable Terminal Sandbox": "启用终端沙箱",
    "Encountered an error while sending a message.": "发送消息时遇到错误。",
    "Enter API Key": "输入 API 密钥",
    "Enter URL pattern...": "输入 URL 模式...",
    "Enter a prompt...": "输入提示词...",
    "Enter file or directory path...": "输入文件或目录路径...",
    "Enter tool name or server...": "输入工具名称或服务器...",
    "Enter your feedback here...": "在此处输入您的反馈...",
    "Environment variables": "环境变量",
    "Error": "错误",
    "Error occurred": "发生错误",
    "Execute URLs": "执行 URL",
    "Exit code": "退出码",
    "Explain and Fix in Current Conversation": "在当前会话中解释并修复",
    "Explorer": "资源管理器",
    "External tools the agent can call via Model Context Protocol.": "智能体可以通过模型上下文协议 (MCP) 调用的外部工具。",
    "Failed": "已失败",
    "Failed to save settings": "保存设置失败",
    "Failed to send": "发送失败",
    "Failed to send message": "发送消息失败",
    "Fast": "快",
    "Feedback Type": "反馈类型",
    "File Access Rules": "文件访问规则",
    "File Permissions": "文件权限",
    "File outline": "文件大纲",
    "Files": "文件",
    "Font Name": "字体名称",
    "Font Size": "字体大小",
    "Font name used for a label.": "用于标签的字体名称。",
    "Font size used for a label.": "用于标签的字体大小。",
    "For any feedback that does not fit into the above categories.": "适用于不属于上述类别的任何反馈。",
    "General": "常规",
    "General Settings": "通用设置",
    "Gives a hint on where to put edge labels.": "提供有关在何处放置边缘标签的提示。",
    "Global": "全局",
    "Go To Projects": "前往项目",
    "Go to Projects": "前往项目",
    "Help & Feedback": "帮助与反馈",
    "Hide logs": "隐藏日志",
    "Highlight After Accept": "接受建议后高亮",
    "Highlight newly inserted text after accepting a Tab completion.": "接受 Tab 键补全建议后，高亮显示新插入的文本。",
    "History": "历史记录",
    "Idle": "空闲",
    "If enabled, you can manage your conversations from the Antigravity website. Please reload the application to apply this setting.": "启用后，您可以从 Antigravity 网站管理您的会话。请重新加载应用程序以应用此设置。",
    "Include Jetski Default Customizations": "包含 Jetski 默认自定义项",
    "Inherit": "继承",
    "Inherit System": "跟随系统",
    "Inherits from": "继承自",
    "Initializing...": "正在初始化...",
    "Inline Edge Labels": "内联边缘标签",
    "Installed MCP Servers": "已安装的 MCP 服务器",
    "Invalid API Key": "无效的 API 密钥",
    "Invalid model label:": "无效的模型标签：",
    "Keep In Menu Bar": "保持在菜单栏中",
    "LAST_APPLIED": "上次应用",
    "Language Server": "语言服务器",
    "Learn more": "了解更多",
    "License": "许可协议",
    "Light": "浅色",
    "Local Permissions": "本地权限",
    "Log file": "日志文件",
    "Logs": "日志",
    "MCP Tools": "MCP 工具",
    "Manage your plan, credentials, and general preferences.": "管理您的方案、凭据和通用首选项。",
    "Manually customize individual settings.": "手动自定义单个设置。",
    "Marketing Emails": "营销邮件",
    "Max output tokens": "最大输出 Token 数",
    "Model": "模型",
    "Model Name": "模型名称",
    "Model Selection": "模型选择",
    "Model parameters": "模型参数",
    "Models": "模型选择",
    "Modify scoped permissions, folders, and agent settings like Sandbox and Terminal Command Execution.": "修改特定范围的权限、文件夹以及沙箱和终端命令执行等智能体设置。",
    "NEVER_APPLIED": "从未应用",
    "Network Access Rules": "网络访问规则",
    "Network Permissions": "网络权限",
    "New Chat": "新建对话",
    "New Conversation": "新建对话",
    "Next": "下一步",
    "No MCP Servers": "无 MCP 服务器",
    "No active tasks": "没有活动中的任务",
    "No agent client available to start conversation": "无可用智能体客户端以启动会话",
    "No agents running": "没有正在运行的智能体",
    "No diagnostics main service found": "未找到诊断主服务",
    "No files selected": "未选择文件",
    "No logs available": "无可用日志",
    "No project selected": "未选择项目",
    "No project selected or project management not available.": "未选择项目或项目管理不可用。",
    "No recent chats": "没有最近的对话",
    "No trajectory IDs found.": "未找到运行轨迹 ID。",
    "No updates": "无可用更新",
    "Not Signed In": "未登录",
    "Not in Project": "不在项目中",
    "Notice": "通知",
    "Notifications are disabled in remote control mode.": "在远程控制模式下，通知已被禁用。",
    "OK": "确定",
    "Onboarding": "新手引导",
    "Open": "打开",
    "Open Antigravity": "打开 Antigravity",
    "Open Documentation": "打开文档",
    "Open System Preferences": "打开系统首选项",
    "Open files in the background if Agent creates or edits them": "如果智能体创建或编辑了文件，则在后台打开这些文件",
    "Open settings": "打开设置",
    "Output": "输出",
    "Outside of folders file access policy": "文件夹外部文件访问策略",
    "Paths the agent can modify inside this workspace.": "智能体在此工作区中可以修改的路径。",
    "Paths the agent can modify.": "智能体可以修改的路径。",
    "Paths the agent can read inside this workspace.": "智能体在此工作区中可以读取的路径。",
    "Paths the agent can read.": "智能体可以读取的路径。",
    "Permission Request": "权限请求",
    "Permission requested": "请求权限",
    "Permissions": "权限列表",
    "Permissions saved": "权限已保存",
    "Port Anchor Offset": "端口锚点偏移",
    "Port Constraints": "端口约束",
    "Port Index": "端口索引",
    "Port Side": "端口侧",
    "Predict the location of your next edit and navigates you there with a tab keypress.": "预测您下一次编辑的位置，并通过按下 Tab 键导航至该位置。",
    "Prevent Sleep": "防止系统休眠",
    "Prevent the computer from sleeping while the app is running.": "在应用程序运行期间防止计算机进入睡眠状态。",
    "Privacy Policy": "隐私政策",
    "Process ID": "进程 ID",
    "Project validation failed": "项目验证失败",
    "Project-Specific Settings": "特定项目设置",
    "Projects": "项目",
    "Prompt for approval before running browser scripts.": "在运行浏览器脚本前进行提示并请求批准。",
    "Provide Feedback": "意见反馈",
    "Proxy Host": "代理主机",
    "Proxy Port": "代理端口",
    "Proxy Settings": "代理设置",
    "Quickly add and update imports with a tab keypress.": "通过按下 Tab 键快速添加和更新导入。",
    "Quit": "退出",
    "Reason": "原因",
    "Receive product updates, tips, and promotions from Google Antigravity via email.": "通过电子邮件接收来自 Google Antigravity 的产品更新、提示和促销信息。",
    "Recent work": "最近工作",
    "Refresh": "刷新",
    "Reload Window": "重新加载窗口",
    "Remaining Credits": "剩余额度",
    "Remote Control": "远程控制",
    "Remove": "移除",
    "Rename": "重命名",
    "Request Review": "请求审查",
    "Require Review": "需要审查",
    "Reset App": "重置应用",
    "Reset Zoom": "重置缩放",
    "Restarting...": "正在重启...",
    "Restore Defaults": "恢复默认值",
    "Restricts agent tools to a secure, isolated local sandbox.": "将智能体工具限制在安全、隔离的本地沙箱中。",
    "Review Policy": "审查策略",
    "Rollback": "还原",
    "Rollback completed": "还原完成",
    "Rolling back...": "正在还原...",
    "Running": "运行中",
    "Running command...": "正在运行命令...",
    "Sandbox": "沙箱",
    "Sandbox Allow Network": "沙箱允许网络",
    "Save": "保存",
    "Save Keys": "保存密钥",
    "Save Settings": "保存设置",
    "Save Subagent": "保存子智能体",
    "Scheduled Tasks": "计划任务",
    "Search": "搜索",
    "Search codebase": "搜索代码库",
    "Security Notice & Data Use": "安全声明与数据使用",
    "Security Preset": "安全预设",
    "Security warning": "安全警告",
    "Select Model": "选择模型",
    "Select Model to Send Message": "选择发送消息的模型",
    "Select Workspace": "选择工作区",
    "Select a directory": "选择目录",
    "Select a file": "选择一个文件",
    "Select a model": "选择模型",
    "Select a model to send message": "选择一个发送消息的模型",
    "Select a model using the model selector in the input box": "在输入框中使用模型选择器来选择模型",
    "Select one of the": "选择其中一个",
    "Selected": "已选择",
    "Selected files": "选中的文件",
    "Send": "发送",
    "Send Input": "发送输入",
    "Send feedback as": "发送反馈身份为",
    "Set the speed of tab suggestions": "设置 Tab 建议提示的出现速度",
    "Setting up": "正在配置",
    "Settings": "设置",
    "Settings saved successfully": "设置保存成功",
    "Share": "共享",
    "Shortcuts": "快捷键",
    "Show \"Edit\" and \"Chat\" buttons when selecting text in the editor.": "在编辑器中选择文本时显示“编辑”和“聊天”操作按钮。",
    "Show Selection Actions": "显示选择区操作按钮",
    "Show logs": "显示日志",
    "Show suggestions when typing in the editor": "在编辑器中键入时显示建议",
    "Sign In": "登录",
    "Sign Out": "退出登录",
    "Sign in with Google": "使用 Google 账号登录",
    "Skip": "跳过",
    "Slow": "慢",
    "Software": "软件",
    "Start Subagent": "启动子智能体",
    "Stop": "停止",
    "Stop Subagent": "停止子智能体",
    "Strict": "严格",
    "Strict Mode": "严格模式",
    "Subagent Description": "子智能体描述",
    "Subagent Name": "子智能体名称",
    "Subagent cancelled": "子智能体已取消",
    "Subagent completed": "子智能体已完成",
    "Subagent failed": "子智能体已失败",
    "Subagent running...": "子智能体正在运行...",
    "Subagents": "子智能体",
    "Submit": "提交",
    "Success": "成功",
    "Success!": "成功！",
    "Suggestions": "自动补全建议",
    "Suggestions in Editor": "编辑器内补全建议",
    "System": "系统",
    "System prompt": "系统提示",
    "THEME": "主题模式",
    "Tab Gitignore Access": "Tab 键 Gitignore 访问",
    "Tab Speed": "Tab 建议速度",
    "Tab to Import": "Tab 键自动导入",
    "Tab to Jump": "Tab 键智能跳转",
    "Target": "目标",
    "Task output": "任务输出",
    "Task status": "任务状态",
    "Tasks": "任务",
    "Team of subagents to do long running work": "用于执行长期任务的子智能体团队",
    "Temperature": "温度",
    "Terminal": "终端",
    "Terminal & Tooling Permissions": "终端与工具权限",
    "Terminal Commands": "终端命令",
    "Terminal command automatically proceeds if the command runs inside the sandbox. Otherwise, it requests review.": "如果命令在沙箱内运行，终端命令会自动继续。否则，它将请求审查。",
    "Terminal commands always require review and the agent cannot access files outside of its given workspaces.": "终端命令始终需要审查，且智能体无法访问其给定工作区之外的文件。",
    "Terminal commands the agent can execute in this workspace.": "智能体在此工作区中可以执行的终端命令。",
    "Terminal commands the agent can execute.": "智能体可以执行的终端命令。",
    "Terminate task": "终止任务",
    "Terms and Privacy:": "条款与隐私：",
    "Terms of Service": "服务条款",
    "Terms of Service & Data Use": "服务条款与数据使用",
    "Thank you! Your feedback has been submitted successfully.": "谢谢！您的反馈已成功提交。",
    "The app will be accessible from the menu bar and will keep running in the background when all windows are closed.": "当所有窗口关闭时，应用程序仍可通过系统菜单栏访问并在后台继续运行。",
    "The breakdown below shows token usage from customizations like skills, rules, and MCP. If the budget is exceeded, large customizations will be truncated automatically.": "下方明细显示了技能、规则和 MCP 等自定义项的 Token 使用量。如果超出预算，大型自定义项将被自动截断。",
    "The offset to the port position where connections shall be attached.": "连接应附加到的端口位置的偏移量。",
    "Theme": "主题",
    "Theme Mode": "主题模式",
    "This command will run outside the sandbox.": "此命令将在沙箱外部运行。",
    "This option is disabled by your organization.": "此选项已被您的组织禁用。",
    "This option is disabled while strict mode is enabled.": "启用严格模式时，此选项将被禁用。",
    "This setting cannot be changed while strict mode is enabled.": "启用严格模式时，无法更改此设置。",
    "This setting is managed by your organization.": "此设置由您的组织管理。",
    "This will permanently delete all chat history.": "这将永久删除所有对话历史记录。",
    "To modify notification settings, open your operating system's system preferences.": "若要修改通知设置，请打开您操作系统的系统设置。",
    "Toggle Developer Tools": "切换开发者工具",
    "Toggle Fullscreen": "切换全屏",
    "Toggle Incognito Mode \u2014 disables knowledge and conversation history": "切换无痕模式 —— 禁用知识和会话历史",
    "Token Usage": "Token 使用量",
    "Tool": "工具",
    "Top K": "Top K",
    "Top P": "Top P",
    "Translate": "翻译",
    "Translating...": "正在翻译...",
    "Translation completed": "翻译完成",
    "Type a message": "输入消息",
    "Type a message...": "输入消息...",
    "URLs the agent can actuate on in this workspace.": "智能体在此工作区中可以操作的 URL。",
    "URLs the agent can actuate on using the browser.": "智能体可以使用浏览器操作的 URL。",
    "URLs the agent can read or open in the browser.": "智能体可以在浏览器中读取或打开的 URL。",
    "URLs the agent can read or open in this workspace.": "智能体在此工作区中可以读取或打开的 URL。",
    "Unimplemented": "未实现",
    "Upgrade": "升级",
    "Upgrade to Pro": "升级到专业版",
    "Use AI Credits": "使用 AI 额度",
    "User Settings": "用户设置",
    "User prompt": "用户提示",
    "Verbose agent chat": "详细智能体对话",
    "Version": "版本",
    "View Plan": "查看方案",
    "Warning": "警告",
    "Warning!": "警告！",
    "What functionality you expect your account tier to have available that is missing": "您的账户级别中缺少的您期望的功能",
    "When enabled, \"Explain and Fix\" actions will continue in the current conversation instead of starting a new one.": "启用时，“解释并修复”操作将在当前会话中继续，而不是启动新会话。",
    "When enabled, Agent can use browser tools to open URLs, read web pages, and interact with browser content. This allows the Agent access to important (and often critical) knowledge and methods of validation, but any browser integration does increase exposure to external malicious parties for security exploits.": "启用后，智能体可以使用浏览器工具打开 URL、读取网页并与网页内容进行交互。这能让智能体获取重要（且通常是关键的）知识和验证方法，但任何 browser 集成都会增加遭受外部恶意方安全漏洞利用的风险。",
    "When enabled, Agent will use IDE's shell integration to detect and report terminal command execution.": "启用后，智能体将使用 IDE 的 shell 集成来检测并报告终端命令的执行。",
    "When enabled, Agent will use IDE's shell integration to detect and report terminal command execution. When disabled, the agent will use its own shell. Restart the application for this to take effect.": "启用后，智能体将使用 IDE 的 shell 集成来检测并报告终端命令的执行。禁用后，智能体将使用自己的 shell。重启应用程序以使此设置生效。",
    "When enabled, enforces settings that prevent the agent from autonomously running targeted exploits and requires human review for all agent actions. Visit antigravity.google/docs/strict-mode for details.": "启用后，将强制执行防止智能体自主运行针对性漏洞利用的设置，并对所有智能体操作要求人工审查。有关详细信息，请访问 antigravity.google/docs/strict-mode。",
    "When enabled, sandboxed commands are allowed to make network requests.": "启用后，沙箱命令允许进行网络请求。",
    "When enabled, terminal commands run with sandbox restrictions.": "启用后，终端命令将在沙箱限制下运行。",
    "When enabled, the agent will include default customizations, including default skills.": "启用后，智能体将包含默认的自定义项，包括默认技能。",
    "When running commands, the agent will try to use this address, and fall back to to the \"connector.host.featureDefault\" host if not defined.  Note: hosts set here with auto-run enabled will have internet access restricted soon.": "在运行命令时，智能体将尝试使用此地址，如果未定义，将回退到“connector.host.featureDefault”主机。注意：在此处设置且启用了自动运行的主机，其互联网访问权限很快将受到限制。",
    "When toggled on, Antigravity collects usage data to help Google enhance performance and features.": "开启后，Antigravity 将收集使用数据，以帮助 Google 提升性能和功能。",
    "Working directory": "工作目录",
    "Workspace": "工作区",
    "Workspace Command Access": "工作区命令访问",
    "Workspace File Access": "工作区文件访问",
    "Workspace Mode": "工作区模式",
    "Workspace Settings": "工作区设置",
    "Workspace Web Access": "工作区网页访问",
    "Workspace path": "工作区路径",
    "Worktree": "工作区",
    "You currently don't have any MCP Servers installed. Add an MCP server above": "您当前未安装任何 MCP 服务器。请在上方添加 MCP 服务器。",
    "Your Plan:": "您的方案：",
    "Your model does not support this media. Please select a different model to send this message, or remove the media.": "您的模型不支持此类媒体文件。请选择其他模型来发送此消息，或移除该媒体文件。",
    "Zoom In": "放大",
    "Zoom Level": "缩放比例",
    "Zoom Out": "缩小",
    "global settings": "全局设置",
    "options. Agent settings and permissions can be further customized below.": "选项。智能体设置和权限可以在下方进一步自定义。",
    "original version": "原始版本",
    "your plan": "您的方案"
  };

  const regexRules = [
    { pattern: /^Version\s*:\s*(v?\d+(\.\d+)*)$/i, replacement: "版本: $1" },
    { pattern: /^Version\s+(v?\d+(\.\d+)*)$/i, replacement: "版本 $1" },
    { pattern: /(\d+(\.\d+)?)%\s+of the customization budget is available\./i, replacement: "可用自定义预算为 $1%。" },
    { pattern: /Skills\s*\((\d+)\)/i, replacement: "技能 ($1)" },
    { pattern: /Skills\s*\((\d+(\.\d+)%)\)\s*(\d+)/i, replacement: "技能 ($1) $3" },
    { pattern: /Show\s*(\d+)\s*breakdowns?/i, replacement: "显示 $1 项明细" },
    { pattern: /Plugin:\s*(.+)/i, replacement: "插件: $1" },
    { pattern: /Your Plan:\s*(.+)/i, replacement: "您的方案: $1" }
  ];

  function tryTranslate(text) {
    if (!text) return null;
    const trimmed = text.trim();
    if (dictionary[trimmed]) {
      return text.replace(trimmed, dictionary[trimmed]);
    }
    for (const [eng, chi] of Object.entries(dictionary)) {
      if (trimmed === eng || trimmed.toLowerCase() === eng.toLowerCase()) {
        return text.replace(eng, chi);
      }
    }
    // Apply regex rules
    for (const rule of regexRules) {
      if (rule.pattern.test(text)) {
        return text.replace(rule.pattern, rule.replacement);
      }
    }
    return null;
  }

  function translateNode(node) {
    if (!node) return;
    if (node.nodeType === Node.TEXT_NODE) {
      const translated = tryTranslate(node.nodeValue);
      if (translated !== null && node.nodeValue !== translated) {
        node.nodeValue = translated;
      }
    } else if (node.nodeType === Node.ELEMENT_NODE) {
      if (node.placeholder) {
        const translated = tryTranslate(node.placeholder);
        if (translated !== null) node.placeholder = translated;
      }
      if (node.tagName === 'INPUT' && (node.type === 'button' || node.type === 'submit')) {
        const translated = tryTranslate(node.value);
        if (translated !== null) node.value = translated;
      }
      if (node.title) {
        const translated = tryTranslate(node.title);
        if (translated !== null) node.title = translated;
      }
      if (node.tagName === 'IFRAME') {
        observeIframe(node);
      }
      if (node.shadowRoot) {
        observeShadowRoot(node.shadowRoot);
        translateNode(node.shadowRoot);
      }
      for (let i = 0; i < node.childNodes.length; i++) {
        translateNode(node.childNodes[i]);
      }
    }
  }

  const shadowRoots = new Set();
  function observeShadowRoot(shadowRoot) {
    if (shadowRoots.has(shadowRoot)) return;
    shadowRoots.add(shadowRoot);
    console.log("[Antigravity Translator] Observing Shadow Root:", shadowRoot);
    const shadowObserver = new MutationObserver(() => {
      shadowObserver.disconnect();
      translateNode(shadowRoot);
      shadowObserver.observe(shadowRoot, { childList: true, subtree: true, characterData: true });
    });
    shadowObserver.observe(shadowRoot, { childList: true, subtree: true, characterData: true });
  }

  const iframes = new Set();
  function observeIframe(iframe) {
    if (iframes.has(iframe)) return;
    iframes.add(iframe);
    const setupIframe = () => {
      try {
        if (iframe.contentDocument && iframe.contentDocument.body) {
          console.log("[Antigravity Translator] Observing IFrame:", iframe);
          const iframeObserver = new MutationObserver(() => {
            iframeObserver.disconnect();
            translateNode(iframe.contentDocument.body);
            iframeObserver.observe(iframe.contentDocument.body, { childList: true, subtree: true, characterData: true });
          });
          iframeObserver.observe(iframe.contentDocument.body, { childList: true, subtree: true, characterData: true });
          translateNode(iframe.contentDocument.body);
        }
      } catch (e) {
        // Cross-origin iframes
      }
    };
    iframe.addEventListener('load', setupIframe);
    setupIframe();
  }

  function runTranslation() {
    try {
      if (document.body) {
        translateNode(document.body);
      }
    } catch(e) {
      console.error("[Antigravity Translator] Translation error:", e);
    }
  }

  const originalAttachShadow = Element.prototype.attachShadow;
  if (originalAttachShadow) {
    Element.prototype.attachShadow = function(init) {
      const shadowRoot = originalAttachShadow.call(this, init);
      console.log("[Antigravity Translator] Shadow root attached on:", this);
      setTimeout(() => {
        observeShadowRoot(shadowRoot);
        translateNode(shadowRoot);
      }, 0);
      return shadowRoot;
    };
  }

  const observer = new MutationObserver((mutations) => {
    let shouldTranslate = false;
    for (const mutation of mutations) {
      if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
        shouldTranslate = true;
        break;
      }
      if (mutation.type === 'characterData') {
        const target = mutation.target;
        const translated = tryTranslate(target.nodeValue);
        if (translated !== null && target.nodeValue !== translated) {
          observer.disconnect();
          target.nodeValue = translated;
          observer.observe(document.body, { childList: true, subtree: true, characterData: true });
        }
      }
    }
    if (shouldTranslate) {
      observer.disconnect();
      runTranslation();
      observer.observe(document.body, { childList: true, subtree: true, characterData: true });
    }
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
      runTranslation();
      if (document.body) {
        observer.observe(document.body, { childList: true, subtree: true, characterData: true });
      }
    });
  } else {
    runTranslation();
    if (document.body) {
      observer.observe(document.body, { childList: true, subtree: true, characterData: true });
    }
  }
})();
"""
        # Replace or append injection
        marker = "// --- Antigravity Chinese Translation Injection ---"
        if marker in content:
            parts = content.split(marker)
            content = parts[0] + injection
            print("    [+] Updated DOM Translation Observer (preload.js)")
        else:
            content += injection
            print("    [+] Injected DOM Translation Observer (preload.js)")
            
        with open(preload_js_path, 'w', encoding='utf-8') as f:
            f.write(content)

def run_translation_process():
    """Main function to backup, unpack, translate, and repack."""
    print("="*60)
    print("          Antigravity UI Chinese Translator Tool          ")
    print("="*60)
    
    if not os.path.exists(ASAR_PATH):
        print(f"[-] Error: Could not locate app.asar at {ASAR_PATH}")
        return False
        
    running = check_process_running()
    if running:
        print(f"[-] Error: Cannot proceed. The following processes are running: {', '.join(running)}")
        print("    Please close the Antigravity application first to unlock files.")
        return False
        
    # Step 1: Backup
    if not os.path.exists(BACKUP_PATH):
        print(f"[*] Creating backup of app.asar -> app.asar.bak...")
        try:
            shutil.copy2(ASAR_PATH, BACKUP_PATH)
            print("    [+] Backup created successfully.")
        except Exception as e:
            print(f"[-] Error making backup: {e}")
            return False
    else:
        print("[~] Original backup (app.asar.bak) already exists. Skipping backup.")
        
    # Step 2: Clean and create temp extract folder
    if os.path.exists(TEMP_EXTRACT_DIR):
        shutil.rmtree(TEMP_EXTRACT_DIR)
    os.makedirs(TEMP_EXTRACT_DIR)
    
    # Step 3: Extract asar
    print("[*] Extracting app.asar...")
    try:
        subprocess.run(f'npx asar extract "{ASAR_PATH}" "{TEMP_EXTRACT_DIR}"', shell=True, check=True)
        print("    [+] Unpacked successfully.")
    except Exception as e:
        print(f"[-] Error extracting app.asar: {e}")
        return False
        
    # Step 4: Translate files
    try:
        translate_files()
    except Exception as e:
        print(f"[-] Error translating files: {e}")
        return False
        
    # Step 5: Repack asar
    print("[*] Repacking files into app.asar...")
    try:
        subprocess.run(f'npx asar pack "{TEMP_EXTRACT_DIR}" "{ASAR_PATH}"', shell=True, check=True)
        print("    [+] Repacked successfully.")
    except Exception as e:
        print(f"[-] Error repacking app.asar: {e}")
        return False
        
    # Step 6: Cleanup temp directory
    print("[*] Cleaning up temporary build folders...")
    try:
        shutil.rmtree(TEMP_EXTRACT_DIR)
        print("    [+] Done.")
    except Exception as e:
        print(f"[!] Warning: Could not remove temp folder: {e}")
        
    print("\n[+] SUCCESS: Antigravity UI has been translated to Chinese!")
    print("    You can now open the Antigravity application.")
    return True

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == '--rollback':
        rollback()
    else:
        run_translation_process()
