# Proxy Config Converter - Claude 配置注入工具

自动将 Claude 节点、策略组和规则注入到机场订阅配置中，解决手动更新的痛点。

## 功能特性

- ✅ 支持 **Clash (YAML)** 和 **Surge/Surfboard (CONF)** 两种格式
- ✅ 自动注入 Claude 专用节点、策略组和路由规则
- ✅ 智能去重，避免重复添加
- ✅ **完全保留原文件格式**（文本插入方式，不重构文件）
- ✅ 最小化修改（YAML +10行，CONF +13行）

## 使用场景

**痛点：** 机场订阅会定期更新，每次更新后需要手动添加 Claude 配置

**解决方案：** 下载机场最新订阅 → 运行转换器 → 自动注入 Claude 配置 → 完成！

## 快速开始

### 1. 首次配置

**创建配置文件：**

```bash
# 复制示例配置
cp claude_config.yaml.example claude_config.yaml

# 编辑配置文件，填入你的真实节点信息
# 可以使用任意文本编辑器
vim claude_config.yaml
```

**⚠️ 安全提示：**
- `claude_config.yaml` 包含你的服务器信息和密码，**不要提交到 git**
- 已在 `.gitignore` 中排除，确保不会意外泄露

### 2. 运行转换器

**方法 1：使用快速启动脚本（推荐）**

```bash
# 首次运行会自动创建虚拟环境并安装依赖
./run.sh "Dler Cloud.yaml"
./run.sh "Dler Cloud.conf"
```

**方法 2：直接运行 Python 脚本**

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 运行转换器
python converter.py "Dler Cloud.yaml"
python converter.py "Dler Cloud.conf"
```

### 输出文件

输出文件自动命名为：`<原文件名>-local-claude-YYYYMMDD.<后缀>`

例如：
- `Dler Cloud.yaml` → `Dler Cloud-local-claude-20251025.yaml`
- `Dler Cloud.conf` → `Dler Cloud-local-claude-20251025.conf`

## 注入内容

- **Claude 节点**：从 `claude_config.yaml` 读取（默认 3 个节点）
- **Claude 策略组**：自动创建 `Claude` 策略组，包含所有 Claude 节点
- **Claude 路由规则**：6 条域名规则，自动插入到顶部优先匹配

```
DOMAIN,api.anthropic.com,Claude
DOMAIN-SUFFIX,anthropic.com,Claude
DOMAIN-SUFFIX,claude.ai,Claude
DOMAIN-SUFFIX,claudeusercontent.com,Claude
DOMAIN-SUFFIX,segment.io,Claude
DOMAIN-SUFFIX,segment.com,Claude
```

## 格式保持

**重要：** 本工具使用**文本插入方式**，完全保留原文件格式！

### 📊 修改量对比

| 格式 | 原始行数 | 生成行数 | 增加 |
|------|---------|---------|------|
| YAML | 226 | 236 | **+10 行** |
| CONF | 1127 | 1140 | **+13 行** |

**Beyond Compare 对比时：** 只会看到新增的 Claude 配置，其他部分完全一致！

## 注意事项

1. **规则顺序很重要**：Claude 规则会自动插入到最顶部，确保优先匹配
2. **智能去重**：如果配置中已存在 Claude 节点/规则，会自动跳过
3. **保留原配置**：机场订阅的所有配置都会完整保留

## 常见问题

**Q: 如何更新机场订阅？**

从机场下载最新订阅 → 运行 `./run.sh "<订阅文件>"` → 使用生成的带日期文件导入客户端

**Q: 如何添加更多 Claude 节点？**

编辑 `claude_config.yaml` 的 `nodes` 部分，添加新的节点配置即可。

**Q: 支持哪些代理客户端？**

Clash 系列（ClashX Pro、Clash Verge 等）、Surge（Mac/iOS）、Surfboard（Android）

---

MIT License | Created for automating Claude proxy configuration management
