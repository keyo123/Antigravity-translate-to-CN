import re
import shutil

def merge():
    # Back up translate.py
    shutil.copy2("translate.py", "translate.py.tmpbak")
    print("[+] Backed up translate.py to translate.py.tmpbak")
    
    with open("translate.py", "r", encoding="utf-8") as f:
        content = f.read()
        
    # Find the dictionary block
    dict_match = re.search(r'(const dictionary = \{)(.*?)(\};)', content, re.DOTALL)
    if not dict_match:
        print("[-] Could not find dictionary block in translate.py")
        return
        
    dict_start = dict_match.group(1)
    dict_body = dict_match.group(2)
    dict_end = dict_match.group(3)
    
    # Parse existing dictionary keys & values
    # We want to keep the comment separators if possible, or we can just reconstruct them.
    # Actually, a simpler and cleaner way is: we parse all keys and values, then we group and output them sorted.
    # Let's extract entries
    entries = {}
    
    # Regex to match: "Key": "Value", (with potential escapes)
    pattern = r'"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"'
    for match in re.finditer(pattern, dict_body):
        key = match.group(1).replace(r'\"', '"')
        val = match.group(2).replace(r'\"', '"')
        entries[key] = val
        
    print(f"[+] Parsed {len(entries)} existing dictionary entries.")
    
    # Define new translations and updates
    new_translations = {
        "Agent Auto-Fix Lints": "智能体自动修复 Lints",
        "Agent Host Address": "智能体主机地址",
        "Agent Non-Workspace File Access": "智能体非工作区文件访问",
        "Agent Settings": "智能体设置",
        "Agent Team": "智能体团队",
        "Agent cannot modify files outside of the workspace in strict mode.": "在严格模式下，智能体无法修改工作区之外的文件。",
        "Agent security mode": "智能体安全模式",
        "Agent settings and permissions for conversations outside of projects.": "项目之外对话的智能体设置和权限。",
        "Agent will always ask to review in strict mode.": "在严格模式下，智能体将始终要求进行审查。",
        "An error occurred while submitting your feedback. Please try again.": "提交反馈时出错。请重试。",
        "Any error messages seen when trying to log in": "登录时遇到的任何错误消息",
        "Artifact Review Policy": "制品审查策略",
        "Attaching logs requires an email address": "附加日志需要填写电子邮件地址",
        "Automation": "自动化",
        "Chrome Binary Path": "Chrome 浏览器二进制文件路径",
        "Command Palette": "命令面板",
        "Configure external tools via Model Context Protocol.": "通过模型上下文协议 (MCP) 配置外部工具。",
        "Copied!": "已复制！",
        "Create Project": "创建项目",
        "Describe the bug you encountered...": "描述您遇到的错误...",
        "Describe the feature you would like to see...": "描述您希望看到的功能...",
        "Describe your auth or billing issue...": "描述您的身份验证或账单问题...",
        "Display and preserve intermediate thinking steps": "显示并保留中间思考步骤",
        "Edge Label Placement": "边缘标签放置",
        "Edit project name": "编辑项目名称",
        "Enable Shell Integration": "启用 Shell 集成",
        "Enable Terminal Sandbox": "启用终端沙箱",
        "Encountered an error while sending a message.": "发送消息时遇到错误。",
        "Enter URL pattern...": "输入 URL 模式...",
        "Enter file or directory path...": "输入文件或目录路径...",
        "Enter tool name or server...": "输入工具名称或服务器...",
        "Enter your feedback here...": "在此处输入您的反馈...",
        "Execute URLs": "执行 URL",
        "Explain and Fix in Current Conversation": "在当前会话中解释并修复",
        "External tools the agent can call via Model Context Protocol.": "智能体可以通过模型上下文协议 (MCP) 调用的外部工具。",
        "Failed to send": "发送失败",
        "Failed to send message": "发送消息失败",
        "Feedback Type": "反馈类型",
        "For any feedback that does not fit into the above categories.": "适用于不属于上述类别的任何反馈。",
        "Gives a hint on where to put edge labels.": "提供有关在何处放置边缘标签的提示。",
        "Go to Projects": "前往项目",
        "Go To Projects": "前往项目",
        "Inherits from": "继承自",
        "Local Permissions": "本地权限",
        "Manually customize individual settings.": "手动自定义单个设置。",
        "No agent client available to start conversation": "无可用智能体客户端以启动会话",
        "No diagnostics main service found": "未找到诊断主服务",
        "No project selected": "未选择项目",
        "No project selected or project management not available.": "未选择项目或项目管理不可用。",
        "No trajectory IDs found.": "未找到运行轨迹 ID。",
        "Not Signed In": "未登录",
        "Notifications are disabled in remote control mode.": "在远程控制模式下，通知已被禁用。",
        "Open System Preferences": "打开系统首选项",
        "Outside of folders file access policy": "文件夹外部文件访问策略",
        "Project validation failed": "项目验证失败",
        "Remote Control": "远程控制",
        "Request Review": "请求审查",
        "Require Review": "需要审查",
        "Review Policy": "审查策略",
        "Sandbox Allow Network": "沙箱允许网络",
        "Security Notice & Data Use": "安全声明与数据使用",
        "Security Preset": "安全预设",
        "Select one of the": "选择其中一个",
        "Send feedback as": "发送反馈身份为",
        "LAST_APPLIED": "上次应用",
        "NEVER_APPLIED": "从未应用",
        "Restricts agent tools to a secure, isolated local sandbox.": "将智能体工具限制在安全、隔离的本地沙箱中。",
        "Sign In": "登录",
        "Team of subagents to do long running work": "用于执行长期任务的子智能体团队",
        "Terms and Privacy:": "条款与隐私：",
        "Thank you! Your feedback has been submitted successfully.": "谢谢！您的反馈已成功提交。",
        "This option is disabled by your organization.": "此选项已被您的组织禁用。",
        "This setting is managed by your organization.": "此设置由您的组织管理。",
        "To modify notification settings, open your operating system's system preferences.": "若要修改通知设置，请打开您操作系统的系统设置。",
        "Toggle Incognito Mode \\u2014 disables knowledge and conversation history": "切换无痕模式 —— 禁用知识和会话历史",
        "Unimplemented": "未实现",
        "Verbose agent chat": "详细智能体对话",
        "What functionality you expect your account tier to have available that is missing": "您的账户级别中缺少的您期望的功能",
        "When enabled, \"Explain and Fix\" actions will continue in the current conversation instead of starting a new one.": "启用时，“解释并修复”操作将在当前会话中继续，而不是启动新会话。",
        "When enabled, Agent will use IDE's shell integration to detect and report terminal command execution.": "启用后，智能体将使用 IDE 的 shell 集成来检测并报告终端命令的执行。",
        "When enabled, Agent will use IDE's shell integration to detect and report terminal command execution. When disabled, the agent will use its own shell. Restart the application for this to take effect.": "启用后，智能体将使用 IDE 的 shell 集成来检测并报告终端命令的执行。禁用后，智能体将使用自己的 shell。重启应用程序以使此设置生效。",
        "When running commands, the agent will try to use this address, and fall back to to the \"connector.host.featureDefault\" host if not defined.  Note: hosts set here with auto-run enabled will have internet access restricted soon.": "在运行命令时，智能体将尝试使用此地址，如果未定义，将回退到“connector.host.featureDefault”主机。注意：在此处设置且启用了自动运行的主机，其互联网访问权限很快将受到限制。",
        "options. Agent settings and permissions can be further customized below.": "选项。智能体设置和权限可以在下方进一步自定义。",
        "your plan": "您的方案"
    }
    
    # Merge
    merged_count = 0
    for k, v in new_translations.items():
        if k not in entries or entries[k] != v:
            entries[k] = v
            merged_count += 1
            
    print(f"[+] Merged {merged_count} new/updated entries. Total entries: {len(entries)}")
    
    # Format the dictionary body nicely
    # To keep code clean and readable, let's output keys sorted alphabetically, or formatted as a JSON block with indentations
    lines = []
    for k in sorted(entries.keys()):
        # Escape double quotes for JavaScript literal
        k_esc = k.replace('"', '\\"')
        v_esc = entries[k].replace('"', '\\"')
        lines.append(f'    "{k_esc}": "{v_esc}"')
        
    formatted_body = "\n" + ",\n".join(lines) + "\n  "
    
    # Replace in content
    new_content = content[:dict_match.start(2)] + formatted_body + content[dict_match.end(2):]
    
    # Update regexRules as well to add Version rules
    regex_match = re.search(r'(const regexRules = \[)(.*?)(\];)', new_content, re.DOTALL)
    if regex_match:
        rules_body = regex_match.group(2)
        version_rules = '\n    { pattern: /^Version\\s*:\\s*(v?\\d+(\\.\\d+)*)$/i, replacement: "版本: $1" },\n    { pattern: /^Version\\s+(v?\\d+(\\.\\d+)*)$/i, replacement: "版本 $1" },'
        if "Version" not in rules_body:
            new_rules_body = version_rules + rules_body
            new_content = new_content[:regex_match.start(2)] + new_rules_body + new_content[regex_match.end(2):]
            print("[+] Added Version regex rules to regexRules.")
            
    # Write back
    with open("translate.py", "w", encoding="utf-8") as f:
        f.write(new_content)
        
    print("[+] Successfully updated translate.py!")

if __name__ == "__main__":
    merge()
