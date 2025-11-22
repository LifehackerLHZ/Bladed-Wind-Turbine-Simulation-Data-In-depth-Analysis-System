# Git 部署指南

请在终端中按照以下步骤将重构后的项目上传至 GitHub。

## 1. 初始化 Git 仓库

确保你当前处于项目根目录 (`/Users/xiaoxiaoxuan/Downloads/2025068791-作品主文件夹`)。

```bash
# 初始化 git
git init

# 添加所有文件到暂存区
git add .

# 提交代码
git commit -m "Initial commit: Refactor project structure for GitHub"
```

## 2. 关联远程仓库

将本地仓库关联到你提供的 GitHub 地址：

```bash
# 重命名主分支为 main (GitHub 默认推荐)
git branch -M main

# 添加远程仓库地址
git remote add origin git@github.com:LifehackerLHZ/Bladed-Wind-Turbine-Simulation-Data-In-depth-Analysis-System.git
```

## 3. 推送代码

```bash
# 推送到远程仓库
git push -u origin main
```

## 常见问题

- **权限错误**: 如果遇到 `Permission denied (publickey)`，请确保你的电脑已经配置了 SSH Key 并添加到了 GitHub 账户。
- **大文件限制**: 如果提示文件过大（超过 100MB），请检查是否误删了 `.gitignore` 或是否有其他大文件未被忽略。本项目已配置 `.gitignore` 忽略常见依赖和大文件。

