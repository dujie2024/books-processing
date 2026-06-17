# Windsurf DeepSeek 配置指南

## 当前状态

- ✅ DeepSeek API Key 已验证可用
- ✅ 配置文件已创建但未生效
- ❌ Windsurf 右下角未显示 DeepSeek 模型

---

## 问题分析

Windsurf 可能需要通过 **UI 设置** 配置自定义模型，配置文件方式可能不生效。

---

## 解决方案

### 方案1：通过 Windsurf UI 配置（推荐）

**步骤**：
1. 打开 Windsurf 设置：`Ctrl+,`
2. 搜索以下关键词之一：
   - `AI`
   - `Chat`
   - `Model`
   - `Custom Model`
   - `OpenAI Compatible`
3. 找到相关配置项后，添加：
   - **Provider**: `OpenAI Compatible`
   - **Base URL**: `https://api.deepseek.com/v1`
   - **API Key**: `sk-10d45e86a73449f292d9503406401ace`
   - **Model**: `deepseek-v4-pro` 或 `deepseek-v4-flash`
4. 保存并重启 Windsurf

---

### 方案2：检查 Windsurf 版本

某些版本可能不支持自定义模型。

**检查方法**：
1. 打开 Windsurf
2. 点击 `Help` → `About`
3. 查看版本号

**如果不支持**：
- 升级到最新版本
- 或查看官方文档：https://docs.windsurf.ai

---

### 方案3：使用环境变量

某些应用支持通过环境变量配置。

**步骤**：
1. 右键点击 `此电脑` → `属性` → `高级系统设置` → `环境变量`
2. 添加系统环境变量：
   - 变量名：`OPENAI_API_BASE`
   - 变量值：`https://api.deepseek.com/v1`
3. 添加系统环境变量：
   - 变量名：`OPENAI_API_KEY`
   - 变量值：`sk-10d45e86a73449f292d9503406401ace`
4. 重启 Windsurf

---

### 方案4：在对话中手动指定

如果 Windsurf 支持在对话中指定模型，可以尝试：

```
请使用 DeepSeek API (deepseek-v4-pro) 回答这个问题
```

---

## 已创建的配置文件

### 1. Windsurf 配置
**路径**：`C:\Users\Administrator\AppData\Roaming\Codeium\Windsurf\User\settings.json`
**状态**：已创建但未生效

### 2. MCP 配置（已禁用）
**路径**：`c:\Users\Administrator\.codeium\windsurf\mcp_config.json`
**状态**：已禁用（`disabled: true`）

---

## 下一步

1. **尝试方案1**：通过 Windsurf UI 配置
2. **如果失败**：尝试方案3（环境变量）
3. **如果仍失败**：检查 Windsurf 文档或版本

---

## 备用方案

如果 Windsurf 无法配置 DeepSeek，可以考虑：

1. **使用其他工具**：
   - VS Code + Continue.dev
   - Cursor
   - 其他支持自定义模型的 IDE

2. **直接使用 DeepSeek Web**：
   - 访问：https://chat.deepseek.com
   - 登录后直接使用

---

## 联系支持

如果以上方案都不行，可以：
- 查看 Windsurf 官方文档
- 联系 Windsurf 支持
- 在社区寻求帮助

---

**请先尝试方案1（UI配置），这是最可靠的方式。**
