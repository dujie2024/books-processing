# PowerShell 配置说明

## 问题1：中文乱码

### 临时解决方案（当前会话）
```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
chcp 65001
```

### 永久解决方案

#### 方法1：修改PowerShell配置文件

1. 打开PowerShell配置文件：
```powershell
notepad $PROFILE
```

2. 如果提示文件不存在，先创建：
```powershell
New-Item -Path $PROFILE -Type File -Force
```

3. 在配置文件中添加：
```powershell
# 设置UTF-8编码
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

# 设置代码页为UTF-8
chcp 65001 > $null
```

4. 保存并重启PowerShell

#### 方法2：修改VS Code终端设置

1. 打开VS Code设置（Ctrl+,）
2. 搜索 `terminal.integrated.shellArgs.windows`
3. 添加配置：
```json
{
    "terminal.integrated.shellArgs.windows": [
        "-NoExit",
        "-Command",
        "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8"
    ]
}
```

---

## 问题2：无法切换到Terminal

### 可能的原因和解决方案

#### 原因1：快捷键冲突

**解决方案**：
1. 打开VS Code快捷键设置（Ctrl+K Ctrl+S）
2. 搜索 `Terminal: Focus Terminal`
3. 检查快捷键是否为 `Ctrl+\`` 或 `Ctrl+J`
4. 如果冲突，重新设置快捷键

#### 原因2：终端面板被隐藏

**解决方案**：
1. 使用菜单：`View` → `Terminal`
2. 或按快捷键：`Ctrl+\`` 或 `Ctrl+J`
3. 或使用命令面板（Ctrl+Shift+P）：输入 `Terminal: Create New Terminal`

#### 原因3：终端进程崩溃

**解决方案**：
1. 关闭所有终端：`Terminal: Kill All Terminals`
2. 重新打开终端：`Ctrl+\``
3. 如果还不行，重启VS Code

---

## 推荐配置

### VS Code settings.json

```json
{
    // 终端配置
    "terminal.integrated.defaultProfile.windows": "PowerShell",
    "terminal.integrated.profiles.windows": {
        "PowerShell": {
            "source": "PowerShell",
            "args": [
                "-NoExit",
                "-Command",
                "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; chcp 65001 > $null"
            ]
        }
    },
    
    // 编码配置
    "files.encoding": "utf8",
    "files.autoGuessEncoding": true,
    
    // 终端字体（支持中文）
    "terminal.integrated.fontFamily": "Consolas, 'Microsoft YaHei', monospace"
}
```

---

## 快速测试

### 测试中文显示
```powershell
Write-Host "测试中文：你好世界"
Get-ChildItem | Select-Object Name
```

### 测试终端切换
1. 按 `Ctrl+\`` 打开终端
2. 按 `Ctrl+Shift+\`` 创建新终端
3. 按 `Ctrl+PageDown` 切换到下一个终端
4. 按 `Ctrl+PageUp` 切换到上一个终端

---

## 常用快捷键

| 功能 | 快捷键 |
|------|--------|
| 打开/关闭终端 | `Ctrl+\`` |
| 创建新终端 | `Ctrl+Shift+\`` |
| 切换终端 | `Ctrl+PageDown/PageUp` |
| 清屏 | `Ctrl+L` 或 `cls` |
| 终止命令 | `Ctrl+C` |
| 关闭终端 | `Ctrl+D` |

---

## 如果还有问题

1. **重启VS Code**
2. **检查VS Code版本**：确保是最新版本
3. **检查PowerShell版本**：
   ```powershell
   $PSVersionTable
   ```
4. **重置VS Code设置**：删除 `%APPDATA%\Code\User\settings.json`

---

## 本项目特定配置

由于本项目处理中文PDF，建议：

1. **确保UTF-8编码**：所有Python文件和输出都使用UTF-8
2. **终端编码**：PowerShell使用UTF-8（chcp 65001）
3. **文件路径**：支持中文路径（已在代码中处理）
