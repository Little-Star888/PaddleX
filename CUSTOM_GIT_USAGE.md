# PaddleX 自定义 Git 仓库支持

## 功能概述

现在 PaddleX 支持使用自定义的 Git 仓库来安装各个模块，包括 PaddleDetection、PaddleSeg、PaddleOCR 等。

## 使用方法

### 基本语法

```bash
paddlex --install <仓库名称> --git_url <自定义 git 仓库 URL>
```

### 使用示例

#### 1. 安装自定义 PaddleDetection

```bash
# 使用 GitHub 仓库
paddlex --install PaddleDetection --git_url https://github.com/yourname/PaddleDetection.git

# 使用 Gitee 仓库
paddlex --install PaddleDetection --git_url https://gitee.com/yourname/PaddleDetection.git
```

#### 2. 安装自定义 PaddleSeg

```bash
paddlex --install PaddleSeg --git_url https://github.com/yourname/PaddleSeg.git
```

#### 3. 结合其他参数使用

```bash
# 自动确认更新
paddlex --install PaddleDetection --git_url https://github.com/yourname/PaddleDetection.git --update_repos -y

# 不安装依赖
paddlex --install PaddleDetection --git_url https://github.com/yourname/PaddleDetection.git --no_deps
```

## 支持的仓库

- PaddleDetection
- PaddleSeg
- PaddleOCR
- PaddleClas
- PaddleNLP
- PaddleTS
- Paddle3D
- PaddleVideo
- PaddleSpeech
- PaddleMIX
- PARL

## 注意事项

### 1. 仓库格式要求

- 必须使用完整的 git 仓库 URL
- URL 必须以 `http://` 或 `https://` 开头
- 建议以 `.git` 结尾

### 2. 仓库兼容性

- 自定义仓库的 API 应与官方仓库保持兼容
- 建议基于官方仓库的对应分支进行开发
- 确保依赖包的兼容性

### 3. 错误处理

- 如果仓库名称不在官方支持列表中，会显示警告但仍会尝试安装
- 如果 git URL 格式不正确，会提示错误并退出

## 技术实现

### 修改的文件

1. **paddlex/paddlex_cli.py**
   - 添加 `--git_url` 参数
   - 在 `install()` 函数中处理自定义 git_url

2. **paddlex/repo_manager/repo.py**
   - 修改 `update()` 方法支持自定义 git_url
   - 修改 `RepositoryGroupGetter` 类传递参数

3. **paddlex/repo_manager/core.py**
   - 修改 `setup()` 函数支持 custom_git_url 参数
   - 在仓库获取过程中传递自定义 git_url

### 工作流程

1. **参数解析**：解析 `--git_url` 参数并验证格式
2. **仓库设置**：将自定义 git_url 传递给仓库管理系统
3. **仓库更新**：在更新仓库时优先使用自定义 git_url
4. **安装过程**：使用自定义仓库进行正常的安装流程

## 故障排除

### 常见错误

1. **git_url 格式错误**
   ```
   错误：自定义 git_url 必须以 http:// 或 https:// 开头
   ```
   解决：确保 URL 以 `http://` 或 `https://` 开头

2. **仓库不存在**
   ```
   警告：自定义仓库 xxx 不在官方支持列表中，但仍会尝试安装
   ```
   解决：检查仓库名称是否正确，或忽略警告继续安装

3. **网络连接问题**
   ```
   警告：Update xxx from xxx failed, check your network connection
   ```
   解决：检查网络连接，确保能访问指定的 git 仓库

## 开发建议

### 1. 仓库开发

- 基于官方仓库的最新开发分支
- 保持 API 接口的兼容性
- 定期同步官方仓库的更新

### 2. 测试验证

- 先在小规模环境中测试
- 验证基本功能是否正常
- 检查依赖包的兼容性

### 3. 版本管理

- 使用清晰的分支命名
- 记录自定义修改的内容
- 考虑与官方版本的差异

## 总结

通过添加 `--git_url` 参数，PaddleX 现在支持使用自定义的 Git 仓库，这为开发者提供了更大的灵活性，可以方便地使用自己的或第三方的 PaddlePaddle 生态仓库。