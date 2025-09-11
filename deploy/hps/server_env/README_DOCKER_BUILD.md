# 自定义 Docker 镜像构建说明

如需构建自定义 HPS 服务器 Docker 镜像，需要预先下载以下依赖文件到当前目录：

## 必需文件

1. **TensorRT**
    - 文件名: `TensorRT-10.5.0.18.Linux.x86_64-gnu.cuda-12.6.tar.gz`
    - 下载地址: https://developer.nvidia.com/tensorrt-download

2. **cuDNN**
    - 文件名: `cudnn-linux-x86_64-9.5.0.50_cuda12-archive.tar.xz`
    - 下载地址: https://developer.nvidia.com/cudnn-download

## 下载步骤

1. 访问上述 NVIDIA 开发者网站
2. 注册/登录 NVIDIA 开发者账号
3. 选择对应版本的文件下载
4. 将下载的文件放置于本目录 (`deploy/hps/server_env/`) 中

## 验证文件

下载完成后，确保目录包含以下文件：
TensorRT-10.5.0.18.Linux.x86_64-gnu.cuda-12.6.tar.gz
cudnn-linux-x86_64-9.5.0.50_cuda12-archive.tar.xz