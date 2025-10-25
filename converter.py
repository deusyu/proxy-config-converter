#!/usr/bin/env python3
"""
Proxy Config Converter V2 - Claude 配置注入工具（文本插入版）
使用文本插入方式，保持原文件格式不变
"""

import sys
import yaml
import re
from pathlib import Path
from datetime import datetime


class ClaudeConfigInjector:
    def __init__(self, claude_config_path: str = "claude_config.yaml"):
        """初始化配置注入器"""
        self.claude_config = self._load_claude_config(claude_config_path)

    def _load_claude_config(self, config_path: str) -> dict:
        """加载 Claude 配置模板"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def inject_yaml(self, input_file: str, output_file: str):
        """处理 YAML 格式（文本插入方式）"""
        print(f"📖 读取 YAML 文件: {input_file}")

        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # 检查是否已有 Claude 配置
        content = ''.join(lines)
        if 'sentris for claude' in content or 'anthropic.com' in content:
            print("⊙ 检测到已有 Claude 配置，跳过注入")
            print(f"💾 复制到: {output_file}")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            return

        modified_lines = lines.copy()

        # 1. 找到 proxies: 最后一个节点，插入 Claude 节点
        print(f"➕ 添加 {len(self.claude_config['nodes'])} 个 Claude 节点...")
        proxies_insert_pos = self._find_proxies_insert_position(modified_lines)

        claude_nodes_text = self._generate_yaml_nodes()
        modified_lines.insert(proxies_insert_pos, claude_nodes_text)
        print(f"   ✓ 插入位置: 第 {proxies_insert_pos} 行")

        # 2. 找到 proxy-groups: 最后一个组，插入 Claude 策略组
        print(f"➕ 添加 Claude 策略组...")
        groups_insert_pos = self._find_proxy_groups_insert_position(modified_lines)

        claude_group_text = self._generate_yaml_proxy_group()
        modified_lines.insert(groups_insert_pos, claude_group_text)
        print(f"   ✓ 插入位置: 第 {groups_insert_pos} 行")

        # 3. 找到 rules: 第一条规则，插入 Claude 规则
        print(f"➕ 添加 {len(self.claude_config['rules'])} 条 Claude 规则到顶部...")
        rules_insert_pos = self._find_rules_insert_position(modified_lines)

        claude_rules_text = self._generate_yaml_rules()
        modified_lines.insert(rules_insert_pos, claude_rules_text)
        print(f"   ✓ 插入位置: 第 {rules_insert_pos} 行")

        # 4. 保存文件
        print(f"💾 保存到: {output_file}")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(modified_lines)

        print("✅ YAML 格式处理完成！")

    def inject_conf(self, input_file: str, output_file: str):
        """处理 CONF 格式（文本插入方式）"""
        print(f"📖 读取 CONF 文件: {input_file}")

        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # 检查是否已有 Claude 配置
        content = ''.join(lines)
        if 'sentris for claude' in content or 'anthropic.com' in content:
            print("⊙ 检测到已有 Claude 配置，跳过注入")
            print(f"💾 复制到: {output_file}")
            with open(output_file, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            return

        modified_lines = lines.copy()

        # 1. 找到 [Proxy] 段落结束位置，插入 Claude 节点
        print(f"➕ 添加 {len(self.claude_config['nodes'])} 个 Claude 节点...")
        proxy_insert_pos = self._find_conf_proxy_insert_position(modified_lines)

        claude_nodes_text = self._generate_conf_nodes()
        modified_lines.insert(proxy_insert_pos, claude_nodes_text)
        print(f"   ✓ 插入位置: 第 {proxy_insert_pos} 行")

        # 2. 找到 [Proxy Group] 段落结束位置，插入 Claude 策略组
        print(f"➕ 添加 Claude 策略组...")
        group_insert_pos = self._find_conf_proxy_group_insert_position(modified_lines)

        claude_group_text = self._generate_conf_proxy_group()
        modified_lines.insert(group_insert_pos, claude_group_text)
        print(f"   ✓ 插入位置: 第 {group_insert_pos} 行")

        # 3. 找到 [Rule] 段落第一条规则，插入 Claude 规则
        print(f"➕ 添加 {len(self.claude_config['rules'])} 条 Claude 规则...")
        rule_insert_pos = self._find_conf_rule_insert_position(modified_lines)

        claude_rules_text = self._generate_conf_rules()
        modified_lines.insert(rule_insert_pos, claude_rules_text)
        print(f"   ✓ 插入位置: 第 {rule_insert_pos} 行")

        # 4. 保存文件
        print(f"💾 保存到: {output_file}")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.writelines(modified_lines)

        print("✅ CONF 格式处理完成！")

    # ====== YAML 辅助方法 ======

    def _find_proxies_insert_position(self, lines: list) -> int:
        """找到 proxies 最后一个节点后的位置"""
        in_proxies = False
        last_proxy_line = -1

        for i, line in enumerate(lines):
            if line.strip().startswith('proxies:'):
                in_proxies = True
                continue

            if in_proxies:
                # 遇到下一个段落（如 proxy-groups:），停止
                if line.strip() and not line.startswith(' ') and not line.startswith('-'):
                    break
                # 记录最后一个节点行
                if line.strip().startswith('- '):
                    last_proxy_line = i

        return last_proxy_line + 1 if last_proxy_line >= 0 else -1

    def _find_proxy_groups_insert_position(self, lines: list) -> int:
        """找到 proxy-groups 最后一个组后的位置"""
        in_groups = False
        last_group_line = -1

        for i, line in enumerate(lines):
            if line.strip().startswith('proxy-groups:'):
                in_groups = True
                continue

            if in_groups:
                # 遇到下一个段落（如 rules:），停止
                if line.strip() and not line.startswith(' ') and not line.startswith('-'):
                    break
                # 记录最后一个组的最后一行
                if line.strip() and line.startswith(' ') and ':' in line:
                    last_group_line = i

        return last_group_line + 1 if last_group_line >= 0 else -1

    def _find_rules_insert_position(self, lines: list) -> int:
        """找到 rules 第一条规则的位置"""
        for i, line in enumerate(lines):
            if line.strip().startswith('rules:'):
                # 跳过 rules: 行，找到第一条规则
                for j in range(i + 1, len(lines)):
                    if lines[j].strip().startswith('- '):
                        return j
        return -1

    def _generate_yaml_nodes(self) -> str:
        """生成 YAML 格式的 Claude 节点文本"""
        text = ""
        for node in self.claude_config['nodes']:
            # 使用紧凑的单行格式，保持与原文件一致
            node_line = f"    - {{ name: '{node['name']}', type: {node['type']}, server: {node['server']}, port: {node['port']}, cipher: {node.get('cipher', node.get('encrypt-method'))}, password: {node['password']}"

            # 添加可选参数
            if 'udp' in node:
                node_line += f", udp: {str(node['udp']).lower()}"

            # 处理插件
            if 'plugin' in node:
                plugin_opts = node.get('plugin-opts', {})
                node_line += f", plugin: {node['plugin']}, plugin-opts: {{"
                opts_parts = []
                for k, v in plugin_opts.items():
                    if isinstance(v, str):
                        opts_parts.append(f"{k}: {v}")
                    else:
                        opts_parts.append(f"{k}: {v}")
                node_line += ', '.join(opts_parts) + "}"

            node_line += " }\n"
            text += node_line

        return text

    def _generate_yaml_proxy_group(self) -> str:
        """生成 YAML 格式的 Claude 策略组文本"""
        name = self.claude_config['proxy_group']['name']
        group_type = self.claude_config['proxy_group']['type']

        # 构建成员列表
        proxies = self.claude_config['proxy_group']['fallback_proxies'] + \
                  [node['name'] for node in self.claude_config['nodes']]

        proxies_str = ', '.join(f"'{p}'" if ' ' in p else p for p in proxies)

        text = f"    - {{ name: {name}, type: {group_type}, proxies: [{proxies_str}] }}\n"
        return text

    def _generate_yaml_rules(self) -> str:
        """生成 YAML 格式的 Claude 规则文本"""
        text = ""
        claude_group = self.claude_config['proxy_group']['name']

        for idx, domain in enumerate(self.claude_config['rules']):
            if idx == 0:
                rule = f"    - 'DOMAIN,{domain},{claude_group}'\n"
            else:
                rule = f"    - 'DOMAIN-SUFFIX,{domain},{claude_group}'\n"
            text += rule

        return text

    # ====== CONF 辅助方法 ======

    def _find_conf_proxy_insert_position(self, lines: list) -> int:
        """找到 [Proxy] 段落结束位置"""
        in_proxy = False
        last_proxy_line = -1

        for i, line in enumerate(lines):
            if line.strip() == '[Proxy]':
                in_proxy = True
                continue

            if in_proxy:
                # 遇到下一个段落，停止
                if line.strip().startswith('['):
                    break
                # 记录非空行
                if line.strip() and not line.strip().startswith('#'):
                    last_proxy_line = i

        return last_proxy_line + 1 if last_proxy_line >= 0 else -1

    def _find_conf_proxy_group_insert_position(self, lines: list) -> int:
        """找到 [Proxy Group] 段落结束位置"""
        in_group = False
        last_group_line = -1

        for i, line in enumerate(lines):
            if line.strip() == '[Proxy Group]':
                in_group = True
                continue

            if in_group:
                # 遇到下一个段落，停止
                if line.strip().startswith('['):
                    break
                # 记录非空行
                if line.strip() and not line.strip().startswith('#'):
                    last_group_line = i

        return last_group_line + 1 if last_group_line >= 0 else -1

    def _find_conf_rule_insert_position(self, lines: list) -> int:
        """找到 [Rule] 段落第一条规则位置"""
        for i, line in enumerate(lines):
            if line.strip() == '[Rule]':
                # 跳过 [Rule] 行和注释，找到第一条规则
                for j in range(i + 1, len(lines)):
                    if lines[j].strip() and not lines[j].strip().startswith('#'):
                        return j
        return -1

    def _generate_conf_nodes(self) -> str:
        """生成 CONF 格式的 Claude 节点文本"""
        text = "\n"
        for node in self.claude_config['nodes']:
            parts = [
                node['name'],
                node['type'],
                node['server'],
                str(node['port']),
                f"encrypt-method={node.get('cipher', node.get('encrypt-method'))}",
                f"password={node['password']}"
            ]

            # 处理插件
            if 'plugin' in node:
                plugin = node['plugin']
                plugin_opts = node.get('plugin-opts', {})

                if plugin == 'shadow-tls':
                    parts.append(f"obfs={plugin}")
                    if 'host' in plugin_opts:
                        parts.append(f"obfs-host={plugin_opts['host']}")

            # 添加固定参数
            udp = 'true' if node.get('udp', False) else 'false'
            parts.extend([
                f"udp-relay={udp}",
                "no-error-alert=true",
                "tfo=false"
            ])

            text += ' = '.join([parts[0], ', '.join(parts[1:])]) + '\n'

        return text

    def _generate_conf_proxy_group(self) -> str:
        """生成 CONF 格式的 Claude 策略组文本"""
        name = self.claude_config['proxy_group']['name']
        group_type = self.claude_config['proxy_group']['type']

        members = self.claude_config['proxy_group']['fallback_proxies'] + \
                  [node['name'] for node in self.claude_config['nodes']]

        text = f"{name} = {group_type}, {', '.join(members)}\n"
        return text

    def _generate_conf_rules(self) -> str:
        """生成 CONF 格式的 Claude 规则文本"""
        text = "# Claude Rules\n"
        claude_group = self.claude_config['proxy_group']['name']

        for idx, domain in enumerate(self.claude_config['rules']):
            if idx == 0:
                rule = f"DOMAIN,{domain},{claude_group}\n"
            else:
                rule = f"DOMAIN-SUFFIX,{domain},{claude_group}\n"
            text += rule

        text += "\n"  # 添加空行分隔
        return text


def main():
    """主程序入口"""
    print("=" * 60)
    print("🚀 Proxy Config Converter V2 - Claude 配置注入工具")
    print("=" * 60)
    print()

    if len(sys.argv) < 2:
        print("用法:")
        print("  python converter_v2.py <input_file>")
        print()
        print("示例:")
        print("  python converter_v2.py 'Dler Cloud.yaml'")
        print("  python converter_v2.py 'Dler Cloud.conf'")
        print()
        print("输出文件会自动命名为: <原文件名>-local-claude-YYYYMMDD.<后缀>")
        print("例如: Dler Cloud-local-claude-20251025.yaml")
        sys.exit(1)

    input_file = sys.argv[1]
    input_path = Path(input_file)

    if not input_path.exists():
        print(f"❌ 错误: 文件不存在: {input_file}")
        sys.exit(1)

    # 生成输出文件名（带日期）
    today = datetime.now().strftime("%Y%m%d")
    output_file = f"{input_path.stem}-local-claude-{today}{input_path.suffix}"

    # 初始化注入器
    try:
        injector = ClaudeConfigInjector()
    except FileNotFoundError:
        print("❌ 错误: 找不到 claude_config.yaml 配置文件")
        print("请确保 claude_config.yaml 在当前目录下")
        sys.exit(1)

    # 根据文件格式处理
    if input_path.suffix.lower() in ['.yaml', '.yml']:
        injector.inject_yaml(input_file, output_file)
    elif input_path.suffix.lower() == '.conf':
        injector.inject_conf(input_file, output_file)
    else:
        print(f"❌ 错误: 不支持的文件格式: {input_path.suffix}")
        print("支持的格式: .yaml, .yml, .conf")
        sys.exit(1)

    print()
    print("=" * 60)
    print(f"🎉 完成！输出文件: {output_file}")
    print("=" * 60)


if __name__ == "__main__":
    main()
