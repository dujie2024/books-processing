# GitHub 同步指南

**目的**: 将代码库同步到GitHub，防止勒索病毒和数据丢失

---

## 📋 准备工作

### 1. 安装Git

如果还没有安装Git，下载并安装：
- 官网：https://git-scm.com/download/win
- 安装时选择默认选项即可

### 2. 配置Git

```bash
# 配置用户名和邮箱
git config --global user.name "你的用户名"
git config --global user.email "你的邮箱"

# 验证配置
git config --list
```

### 3. 创建GitHub账号

- 访问：https://github.com
- 注册账号（如果还没有）

---

## 🚀 首次同步到GitHub

### 步骤1：初始化Git仓库

```bash
# 进入项目目录
cd "f:\workspace\个人相关\书籍处理"

# 初始化Git仓库（已自动完成）
git init

# 配置Git用户信息（已自动配置）
git config user.name "PDF-Project"
git config user.email "pdf@project.com"

# 查看状态
git status
```

### 步骤2：添加文件到Git

```bash
# 添加所有文件（.gitignore会自动排除不需要的文件）
git add .

# 查看将要提交的文件
git status

# 提交到本地仓库
git commit -m "初始提交：PDF答案隐藏项目"
```

### 步骤3：在GitHub创建仓库

1. 登录GitHub
2. 点击右上角 `+` → `New repository`
3. 填写信息：
   - **Repository name**: `pdf-answer-hider` 或 `书籍处理`
   - **Description**: `PDF答案隐藏工具 - 物理讲义批量处理`
   - **Visibility**: 
     - `Private`（推荐，代码不公开）
     - 或 `Public`（公开）
4. **不要**勾选 `Initialize this repository with a README`
5. 点击 `Create repository`

### 步骤4：连接到GitHub并推送

```bash
# 添加远程仓库（替换为你的GitHub用户名和仓库名）
git remote add origin https://github.com/你的用户名/pdf-answer-hider.git

# 推送到GitHub
git branch -M main
git push -u origin main
```

**如果需要输入密码**：
- GitHub已不支持密码登录
- 需要使用Personal Access Token（个人访问令牌）
- 创建方法见下文

---

## 🔑 创建GitHub Personal Access Token

### 步骤1：生成Token

1. 登录GitHub
2. 点击右上角头像 → `Settings`
3. 左侧菜单 → `Developer settings`
4. `Personal access tokens` → `Tokens (classic)`
5. 点击 `Generate new token` → `Generate new token (classic)`
6. 填写信息：
   - **Note**: `PDF项目同步`
   - **Expiration**: `No expiration`（永不过期）或选择期限
   - **Select scopes**: 勾选 `repo`（完整仓库权限）
7. 点击 `Generate token`
8. **复制Token**（只显示一次，务必保存）

### 步骤2：使用Token

```bash
# 推送时输入：
# Username: 你的GitHub用户名
# Password: 粘贴刚才复制的Token
git push -u origin main
```

### 步骤3：保存Token（可选）

```bash
# 让Git记住Token（Windows）
git config --global credential.helper wincred

# 下次推送时输入一次Token，之后就会自动记住
```

---

## 🔄 日常同步

### 提交更改到本地

```bash
# 查看修改的文件
git status

# 添加修改的文件
git add .

# 提交到本地仓库
git commit -m "更新说明"
```

### 推送到GitHub

```bash
# 推送到GitHub
git push
```

### 常用提交信息示例

```bash
git commit -m "添加新功能：支持数学讲义"
git commit -m "修复bug：中文路径问题"
git commit -m "更新文档：添加使用说明"
git commit -m "优化性能：GPU加速"
git commit -m "重构代码：提取公共函数"
```

---

## 📦 .gitignore 说明

项目已创建 `.gitignore` 文件，以下内容**不会**上传到GitHub：

### 不上传的内容

```
✅ 代码文件（.py）
✅ 文档文件（.md）
✅ 依赖文件（requirements.txt）
✅ README.md

❌ 虚拟环境（.venv/）
❌ 处理输出（output/, 学生版/）
❌ PDF文件（*.pdf）
❌ 历史文档（待清理文档/）
❌ 临时文件（*.log, *.tmp）
❌ OCR模型缓存（.EasyOCR/）
```

### 为什么不上传这些？

1. **虚拟环境**：太大（约2GB），可以用requirements.txt重建
2. **PDF文件**：版权问题，且文件太大
3. **处理输出**：临时文件，不需要备份
4. **历史文档**：已过时，不需要保留
5. **OCR模型**：太大（约100MB），会自动下载

---

## 🔒 安全建议

### 1. 使用Private仓库

```
推荐使用Private（私有）仓库，避免代码和文档泄露
```

### 2. 不要上传敏感信息

```
❌ 不要上传：
- API密钥
- 密码
- 个人信息
- 版权PDF文件
```

### 3. 定期备份

```bash
# 每天工作结束后同步
git add .
git commit -m "每日备份"
git push
```

---

## 🆘 常见问题

### 问题1：推送失败（403错误）

**原因**：Token过期或权限不足

**解决**：
1. 重新生成Token
2. 确保Token有`repo`权限
3. 重新输入Token

### 问题2：推送失败（文件太大）

**原因**：某些文件超过100MB

**解决**：
```bash
# 查看大文件
git ls-files -s | awk '$4 > 100000000 {print $4, $2}'

# 从Git中移除大文件
git rm --cached 大文件路径

# 添加到.gitignore
echo "大文件路径" >> .gitignore

# 重新提交
git commit -m "移除大文件"
git push
```

### 问题3：中文乱码

**解决**：
```bash
# 设置Git支持中文
git config --global core.quotepath false
git config --global gui.encoding utf-8
git config --global i18n.commit.encoding utf-8
git config --global i18n.logoutputencoding utf-8
```

### 问题4：忘记Token

**解决**：
1. 重新生成新的Token
2. 删除旧的Token
3. 使用新Token推送

---

## 📊 推荐的同步频率

### 开发阶段
```
每完成一个功能 → 提交一次
每天工作结束 → 推送到GitHub
```

### 稳定阶段
```
每周 → 推送一次
有重要更新 → 立即推送
```

---

## 🎯 快速命令参考

```bash
# 查看状态
git status

# 添加所有修改
git add .

# 提交到本地
git commit -m "提交说明"

# 推送到GitHub
git push

# 查看提交历史
git log --oneline

# 查看远程仓库
git remote -v

# 拉取最新代码（如果在其他电脑修改了）
git pull
```

---

## ✅ 首次同步检查清单

- [ ] 安装Git
- [ ] 配置Git用户名和邮箱
- [ ] 创建GitHub账号
- [ ] 初始化Git仓库（`git init`）
- [ ] 添加文件（`git add .`）
- [ ] 提交到本地（`git commit -m "初始提交"`）
- [ ] 在GitHub创建仓库
- [ ] 生成Personal Access Token
- [ ] 添加远程仓库（`git remote add origin ...`）
- [ ] 推送到GitHub（`git push -u origin main`）
- [ ] 验证GitHub上能看到代码

---

## 🔄 定期同步检查清单

- [ ] 查看修改（`git status`）
- [ ] 添加修改（`git add .`）
- [ ] 提交到本地（`git commit -m "更新说明"`）
- [ ] 推送到GitHub（`git push`）
- [ ] 验证GitHub上已更新

---

## 📚 参考资源

- Git官方文档：https://git-scm.com/doc
- GitHub官方文档：https://docs.github.com
- Git中文教程：https://www.liaoxuefeng.com/wiki/896043488029600

---

## ✅ 完成后的好处

1. **防止数据丢失**：代码安全存储在GitHub云端
2. **防止勒索病毒**：即使本地被加密，GitHub上有备份
3. **版本控制**：可以回退到任何历史版本
4. **多设备同步**：可以在不同电脑上工作
5. **协作开发**：可以邀请其他人协作

**立即开始同步，保护你的代码！** 🚀
