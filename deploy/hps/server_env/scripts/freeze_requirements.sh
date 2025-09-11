#!/usr/bin/env bash

for device_type in 'gpu' 'cpu'; do
    # 使用关联数组管理参数
    declare -A docker_args=(
        ["gpu"]="--gpus all"
        ["cpu"]=""
    )

    echo "Building for ${device_type} (${docker_args[$device_type]})"
    
    docker run \
        -it \
        ${docker_args[$device_type]} \
        -e DEVICE_TYPE="${device_type}" \
        -e OUID="$(id -u)" \
        -e OGID="$(id -g)" \
        -v "$(pwd)/../../..":/workspace \
        -w /workspace/deploy/hps/server_env \
        --rm \
        "paddlex-hps-rc:${device_type}" \
        /bin/bash scripts/_freeze_requirements.sh
done