# syntax=docker/dockerfile:1.4

ARG DEVICE_TYPE=gpu
ARG ENV_TYPE=prod
ARG PIP_INDEX_URL=https://pypi.org/simple  

# 修复：使用完整版本而不是py3-min版本
FROM nvcr.io/nvidia/tritonserver:24.10-py3 AS triton-base

# GPU base - 使用最新的CUDA 12.x devel版本
FROM nvidia/cuda:12.6.3-cudnn-devel-ubuntu22.04 AS gpu-base

# CPU base
FROM ubuntu:22.04@sha256:1f809e07a0402375e7b2ede95e4c43f5605a83c447d1a4ca9c9d3c4194440104 AS cpu-base

# ===========================================
# 构建阶段 - 包含所有构建依赖
# ===========================================
FROM ${DEVICE_TYPE}-base AS builder

ARG PIP_INDEX_URL
ARG DEVICE_TYPE
ARG ENV_TYPE

ENV DEBIAN_FRONTEND=noninteractive
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_NO_CACHE_DIR=0
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PIP_INDEX_URL=${PIP_INDEX_URL}
ENV PIP_DEFAULT_TIMEOUT=1000
ENV PIP_RETRIES=5

# 使用清华镜像源加速apt更新
RUN sed -i 's/http:\/\/archive.ubuntu.com\/ubuntu/https:\/\/mirrors.tuna.tsinghua.edu.cn\/ubuntu/g' /etc/apt/sources.list \
    && sed -i 's/http:\/\/security.ubuntu.com\/ubuntu/https:\/\/mirrors.tuna.tsinghua.edu.cn\/ubuntu/g' /etc/apt/sources.list

# 一次性安装所有构建依赖
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3.10 \
        python3.10-venv \
        python3.10-dev \
        wget \
        unzip \
        build-essential \
        binutils \
        ccache \
        datacenter-gpu-manager \
    && rm -rf /var/lib/apt/lists/*

# 创建Python虚拟环境
RUN python3.10 -m venv /paddlex/py310
ENV PATH="/paddlex/py310/bin:${PATH}"

# 配置pip使用清华源，增加超时和重试参数，安装pip-tools
RUN python -m pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple \
    && python -m pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn \
    && python -m pip config set global.timeout 1000 \
    && python -m pip config set global.retries 5 \
    && python -m pip install --upgrade pip \
    && python -m pip install pip-tools==7.4.1

# 创建必要目录
RUN mkdir -p /paddlex/{libs,tensorrt,var}

# ===== GPU特定构建步骤 =====
FROM builder AS gpu-builder

# 确保目录存在
RUN mkdir -p /paddlex/libs

# 修改cuDNN文件名为9.5.0.50版本
RUN --mount=type=bind,source=deploy/hps/server_env/cudnn-linux-x86_64-9.5.0.50_cuda12-archive.tar.xz,target=/tmp/cudnn-linux-x86_64-9.5.0.50_cuda12-archive.tar.xz \
    tar -xf /tmp/cudnn-linux-x86_64-9.5.0.50_cuda12-archive.tar.xz -C /paddlex \
    && mv /paddlex/cudnn-linux-x86_64-9.5.0.50_cuda12-archive/lib/* /paddlex/libs/ \
    && rm -rf /paddlex/cudnn-linux-x86_64-9.5.0.50_cuda12-archive

# 使用TensorRT 10.x版本
RUN --mount=type=bind,source=deploy/hps/server_env/TensorRT-10.5.0.18.Linux.x86_64-gnu.cuda-12.6.tar.gz,target=/tmp/TensorRT-10.5.0.18.Linux.x86_64-gnu.cuda-12.6.tar.gz \
    tar -xf /tmp/TensorRT-10.5.0.18.Linux.x86_64-gnu.cuda-12.6.tar.gz -C /paddlex \
    && mv /paddlex/TensorRT-10.5.0.18 /paddlex/tensorrt \
    && rm -rf /paddlex/tensorrt/{data,doc,python,samples}

# ===== CPU特定构建步骤 =====
FROM builder AS cpu-builder

# CPU版本也需要创建libs目录以保持一致性
RUN mkdir -p /paddlex/libs

# ===== 统一构建阶段 =====
FROM ${DEVICE_TYPE}-builder AS unified-builder

# 方案1：从官方Triton容器复制（推荐）
COPY --from=triton-base /opt/tritonserver /paddlex/tritonserver

# 确保可执行文件权限正确
RUN chmod +x /paddlex/tritonserver/bin/tritonserver

# 安装Python依赖
RUN --mount=type=cache,target=/root/.cache/pip \
    --mount=type=bind,source=deploy/hps/server_env/requirements/${DEVICE_TYPE}.txt,target=/tmp/requirements.txt \
    --mount=type=bind,source=deploy/hps/server_env/requirements/${DEVICE_TYPE}_hpi.txt,target=/tmp/hpi_requirements.txt \
    --mount=type=bind,source=deploy/hps/server_env/requirements/${DEVICE_TYPE}_dev.txt,target=/tmp/dev_requirements.txt \
    python -m pip install --timeout 1000 --retries 5 --requirement /tmp/requirements.txt --requirement /tmp/hpi_requirements.txt \
    && if [ "${ENV_TYPE}" = 'dev' ]; then \
        python -m pip install --requirement /tmp/dev_requirements.txt; \
    fi

# 安装PaddleX相关包
RUN --mount=type=bind,source=.,target=/tmp/PaddleX,rw \
    python -m pip install --no-deps /tmp/PaddleX
RUN --mount=type=bind,source=deploy/hps/server_env/paddlex-hps-server,target=/tmp/paddlex-hps-server,rw \
    python -m pip install --no-deps /tmp/paddlex-hps-server

# 清理pip缓存和临时文件
RUN python -m pip cache purge \
    && find /paddlex/py310 -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true \
    && find /paddlex/py310 -name "*.pyc" -delete \
    && find /paddlex/py310 -name "*.pyo" -delete

# ===========================================
# 最终运行时镜像 - 仅包含运行时依赖
# ===========================================

# GPU运行时基础镜像
FROM nvidia/cuda:12.6.3-cudnn-runtime-ubuntu22.04 AS gpu-runtime-base

# CPU运行时基础镜像  
FROM ubuntu:22.04 AS cpu-runtime-base

# 选择运行时基础镜像
FROM ${DEVICE_TYPE}-runtime-base AS runtime

ENV DEBIAN_FRONTEND=noninteractive

# 使用清华镜像源
RUN sed -i 's/http:\/\/archive.ubuntu.com\/ubuntu/https:\/\/mirrors.tuna.tsinghua.edu.cn\/ubuntu/g' /etc/apt/sources.list \
    && sed -i 's/http:\/\/security.ubuntu.com\/ubuntu/https:\/\/mirrors.tuna.tsinghua.edu.cn\/ubuntu/g' /etc/apt/sources.list

# 仅安装运行时必需的依赖，合并多个RUN命令
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        python3.10 \
        libre2-9 \
        libssl3 \
        libb64-0d \
        libnuma1 \
        libcurl4 \
        libarchive13 \
        libgl1-mesa-glx \
        libglib2.0-0 \
        libgomp1 \
    && if [ "${DEVICE_TYPE}" = "gpu" ]; then \
        apt-get install -y --no-install-recommends datacenter-gpu-manager; \
    fi \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# 创建非root用户
RUN groupadd -g 1000 paddlex \
    && useradd -m -s /bin/bash -u 1000 -g 1000 paddlex

# 从构建阶段复制必要文件
COPY --from=unified-builder --chown=paddlex:paddlex /paddlex/py310 /paddlex/py310
COPY --from=unified-builder --chown=paddlex:paddlex /paddlex/tritonserver /opt/tritonserver
COPY --from=unified-builder --chown=paddlex:paddlex /paddlex/libs /paddlex/libs

# GPU特定文件复制
FROM runtime AS gpu-runtime
COPY --from=unified-builder --chown=paddlex:paddlex /paddlex/tensorrt /paddlex/tensorrt

# CPU运行时（无需额外文件）
FROM runtime AS cpu-runtime

# 最终阶段 - 保持原始的stage名称以兼容构建脚本
FROM ${DEVICE_TYPE}-runtime AS deployment

# 设置环境变量
ENV PATH="/paddlex/py310/bin:/opt/tritonserver/bin:${PATH}"
ENV LD_LIBRARY_PATH="/paddlex/libs:${LD_LIBRARY_PATH}"

# GPU特定环境变量
RUN if [ "${DEVICE_TYPE}" = "gpu" ]; then \
        echo 'export LD_LIBRARY_PATH="/paddlex/tensorrt/lib:${LD_LIBRARY_PATH}"' >> /etc/environment; \
    fi

# 创建必要目录并设置权限
RUN mkdir -p /paddlex/var \
    && chown -R paddlex:paddlex /paddlex/var

# ===== GPU特定的CUDA库符号链接设置 =====
RUN if [ "${DEVICE_TYPE}" = "gpu" ]; then \
        # --- CUDA Runtime --- \
        ln -sf /usr/local/cuda/lib64/libcudart.so /paddlex/libs/libcudart.so && \
        ln -sf /usr/local/cuda/lib64/libcudart.so.12 /paddlex/libs/libcudart.so.12 && \
        ln -sf /usr/local/cuda/lib64/libcudart.so.12 /paddlex/libs/libcudart.so.11 && \
        ln -sf /usr/local/cuda/lib64/libcudart.so.12 /paddlex/libs/libcudart.so.11.0 && \
        \
        # --- cuBLAS --- \
        ln -sf /usr/local/cuda/lib64/libcublas.so.12 /paddlex/libs/libcublas.so && \
        ln -sf /usr/local/cuda/lib64/libcublas.so.12 /paddlex/libs/libcublas.so.11 && \
        \
        # --- cuBLASLt（关键！ultra_infer 需要）--- \
        ln -sf /usr/local/cuda/lib64/libcublasLt.so.12 /paddlex/libs/libcublasLt.so && \
        ln -sf /usr/local/cuda/lib64/libcublasLt.so.12 /paddlex/libs/libcublasLt.so.11 && \
        ln -sf /usr/local/cuda/lib64/libcublasLt.so.12 /paddlex/libs/libcublasLt.so.11.0 && \
        \
        # --- cuFFT --- \
        ln -sf /usr/local/cuda/lib64/libcufft.so.12 /paddlex/libs/libcufft.so && \
        ln -sf /usr/local/cuda/lib64/libcufft.so.12 /paddlex/libs/libcufft.so.11 && \
        \
        # --- cuSPARSE --- \
        ln -sf /usr/local/cuda/lib64/libcusparse.so.12 /paddlex/libs/libcusparse.so && \
        ln -sf /usr/local/cuda/lib64/libcusparse.so.12 /paddlex/libs/libcusparse.so.11 && \
        \
        # --- cuSOLVER --- \
        ln -sf /usr/local/cuda/lib64/libcusolver.so.12 /paddlex/libs/libcusolver.so && \
        ln -sf /usr/local/cuda/lib64/libcusolver.so.12 /paddlex/libs/libcusolver.so.11 && \
        \
        # --- cuRAND --- \
        ln -sf /usr/local/cuda/lib64/libcurand.so.10 /paddlex/libs/libcurand.so && \
        ln -sf /usr/local/cuda/lib64/libcurand.so.10 /paddlex/libs/libcurand.so.10 && \
        \
        # --- NVJPEG（关键！ultra_infer 需要 libnvjpeg.so.11）--- \
        ln -sf /usr/local/cuda/lib64/libnvjpeg.so /paddlex/libs/libnvjpeg.so && \
        ln -sf /usr/local/cuda/lib64/libnvjpeg.so /paddlex/libs/libnvjpeg.so.11 && \
        ln -sf /usr/local/cuda/lib64/libnvjpeg.so /paddlex/libs/libnvjpeg.so.11.0 && \
        \
        # --- 其他可能需要的 --- \
        ln -sf /usr/local/cuda/lib64/libnvidia-ml.so.1 /paddlex/libs/libnvidia-ml.so.1 && \
        ln -sf /usr/local/cuda/lib64/libnvidia-ml.so /paddlex/libs/libnvidia-ml.so && \
        \
        # --- cuDNN 兼容性链接（关键修复）--- \
        ln -sf /paddlex/libs/libcudnn.so /paddlex/libs/libcudnn.so.8 && \
        ln -sf /paddlex/libs/libcudnn.so /paddlex/libs/libcudnn.so.8.9.5; \
    fi

# 更新库缓存
RUN ldconfig

# 验证安装（仅在构建时输出，运行时不会显示）
RUN echo "=== Triton Server版本验证 ===" \
    && /opt/tritonserver/bin/tritonserver --version || echo "Triton Server版本检查失败"

# 切换到非root用户
USER paddlex

# 设置工作目录
WORKDIR /paddlex

CMD ["/bin/bash"]