# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

PaddleX 是基于飞桨框架构建的低代码开发工具，集成了 200+ 预训练模型，支持 33 条模型产线，涵盖文本图像智能分析、OCR、目标检测、时序预测等多个领域。项目版本为 3.2.1。

## 核心架构

### 主要模块结构
- `paddlex/` - 核心代码库
  - `pipelines/` - 模型产线实现
  - `modules/` - 单功能模块
  - `utils/` - 工具函数
  - `configs/` - 配置文件
  - `repo_manager/` - 仓库管理，包含 PaddleDetection 等子模块
- `deploy/` - 部署相关代码
- `api_examples/` - API 使用示例

### 关键特性
- **统一推理接口**：标准化不同种类模型的 API 接口
- **多模型组合**：支持复杂任务的模型组合使用
- **多硬件支持**：支持英伟达 GPU、昆仑芯、昇腾、寒武纪等硬件
- **产线化开发**：提供完整的模型训练、推理、部署流程

## 常用开发命令

### 安装和构建
```bash
# 安装基础版本
pip install "paddlex[base]"

# 从源码安装
pip install -e .

# 安装特定功能模块
pip install "paddlex[base,cv,multimodal,ie,trans,ocr]"
```

### 开发和测试
```bash
# 运行产线推理
paddlex --pipeline OCR --input image.jpg --device gpu:0

# 运行测试示例
python api_examples/pipelines/test_ocr.py

# 查看版本
python -c "import paddlex; print(paddlex.__version__)"
```

### 命令行接口
项目提供统一的命令行接口：
```bash
paddlex --pipeline [产线名称] --input [输入文件] --device [设备]
```

## 开发指南

### 代码规范
- 使用 Python 3.8-3.12
- 遵循 PaddlePaddle 代码规范
- 所有公开 API 需要提供中文注释

### 测试
- 测试文件位于 `api_examples/pipelines/` 目录
- 每个产线都有对应的测试脚本
- 使用 `test_*.py` 命名约定

### 配置管理
- 产线配置文件使用 YAML 格式
- 配置文件位于 `paddlex/pipelines/` 目录
- 支持自定义配置和参数调整

## 部署选项

### 高性能推理
- 支持 Paddle Inference 推理后端
- 支持 ONNX Runtime 推理后端
- 支持 CUDA 12

### 服务化部署
- 提供 FastAPI 服务化部署方案
- 支持 Docker 镜像部署
- 支持多卡多实例部署

### 端侧部署
- 支持移动端和嵌入式设备部署
- 支持 Paddle Lite 部署

## 多硬件支持

项目支持多种硬件平台：
- **英伟达 GPU**：完全支持
- **昆仑芯 XPU**：主要模型支持
- **昇腾 NPU**：200+ 模型适配
- **寒武纪 MLU**：主要模型支持
- **海光 DCU**：主要模型支持

## 版本兼容性

- PaddlePaddle 框架版本：3.0.0 及以上
- Python 版本：3.8-3.12
- 操作系统：Linux、Windows、macOS

## 重要提醒

- 代码需要添加中文注释
- 优先编辑现有文件而非创建新文件
- 不要创建不必要的文档文件
- 遵循项目现有的代码风格和架构模式