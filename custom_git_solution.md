# PaddleX 自定义 Git 仓库支持方案

## 方案一：新增 --git_url 参数（推荐）

### 修改 paddlex/paddlex_cli.py
在参数解析部分添加：
```python
install_group.add_argument(
    "--git_url",
    type=str,
    help="Custom git repository URL (e.g., https://github.com/yourname/PaddleDetection.git)",
)
```

在 install() 函数中处理自定义 git_url：
```python
def install(args):
    # ... 现有代码 ...
    
    # 处理自定义 git_url
    if args.git_url:
        # 从 git_url 提取仓库名称
        repo_name = args.git_url.split('/')[-1].replace('.git', '')
        # 动态修改 REPO_META
        if repo_name in REPO_META:
            REPO_META[repo_name]['git_path'] = args.git_url.replace('https://', '').replace('http://', '')
    
    setup(
        repo_names=repo_names,
        no_deps=args.no_deps,
        platform=args.platform,
        update_repos=args.update_repos,
        use_local_repos=args.use_local_repos,
        deps_to_replace=args.deps_to_replace,
    )
```

### 修改 paddlex/repo_manager/repo.py
在 update() 方法中支持自定义 git_url：
```python
def update(self, platform=None, custom_git_url=None):
    """update"""
    branch = self.meta.get("branch", None)
    
    # 优先使用自定义 git_url
    if custom_git_url:
        git_url = custom_git_url
    else:
        git_url = f"https://{platform}{self.git_path}"
    
    with switch_working_dir(self.root_dir):
        try:
            fetch_repo_using_git(branch=branch, url=git_url)
            reset_repo_using_git("FETCH_HEAD")
        except Exception as e:
            logging.warning(
                f"Update {self.name} from {git_url} failed, check your network connection. Error:\n{e}"
            )
```

## 使用方式

### 基本用法
```bash
# 使用自定义 PaddleDetection 仓库
paddlex --install PaddleDetection --git_url https://github.com/yourname/PaddleDetection.git

# 使用自定义 PaddleSeg 仓库
paddlex --install PaddleSeg --git_url https://gitee.com/yourname/PaddleSeg.git
```

### 高级用法
```bash
# 结合其他参数使用
paddlex --install PaddleDetection --git_url https://github.com/yourname/PaddleDetection.git --update_repos -y

# 指定特定分支（在 git_url 中包含）
paddlex --install PaddleDetection --git_url https://github.com/yourname/PaddleDetection.git -b your-branch
```

## 方案二：环境变量配置（备选）

如果不想修改代码，可以通过环境变量实现：

### 设置环境变量
```bash
# 设置自定义 git 前缀
export PADDLE_GIT_PREFIX="https://github.com/yourname"

# 然后正常使用
paddlex --install PaddleDetection
```

### 修改 paddlex/repo_manager/repo.py
```python
def update(self, platform=None):
    """update"""
    branch = self.meta.get("branch", None)
    
    # 检查环境变量
    custom_prefix = os.environ.get('PADDLE_GIT_PREFIX')
    if custom_prefix:
        git_url = f"{custom_prefix}{self.git_path}"
    else:
        git_url = f"https://{platform}{self.git_path}"
    
    with switch_working_dir(self.root_dir):
        try:
            fetch_repo_using_git(branch=branch, url=git_url)
            reset_repo_using_git("FETCH_HEAD")
        except Exception as e:
            logging.warning(
                f"Update {self.name} from {git_url} failed, check your network connection. Error:\n{e}"
            )
```

## 方案三：配置文件方式（企业级）

创建配置文件 `~/.paddlex/config.yml`：
```yaml
custom_repos:
  PaddleDetection: "https://github.com/yourname/PaddleDetection.git"
  PaddleSeg: "https://gitee.com/yourname/PaddleSeg.git"
```

## 注意事项

### 1. 版本兼容性
- 确保自定义仓库的分支结构与官方仓库兼容
- 检查 API 接口是否保持一致

### 2. 依赖管理
- 自定义仓库可能有不同的依赖要求
- 需要手动处理依赖冲突

### 3. 安全性
- 只使用可信的 git 仓库
- 验证仓库的完整性和安全性

### 4. 网络连接
- 确保能够访问自定义 git 仓库
- 考虑网络代理设置

### 5. 维护性
- 定期同步官方仓库的更新
- 记录自定义修改的内容

## 最佳实践建议

1. **开发环境**：使用方案一（--git_url 参数）
2. **生产环境**：使用方案三（配置文件方式）
3. **临时测试**：使用方案二（环境变量方式）

## 测试验证

实现后，请进行以下测试：
```bash
# 测试自定义仓库安装
paddlex --install PaddleDetection --git_url https://github.com/yourname/PaddleDetection.git

# 验证安装成功
python -c "import paddlex; print(paddlex.__version__)"

# 测试基本功能
paddlex --pipeline OCR --input test.jpg --device gpu:0
```