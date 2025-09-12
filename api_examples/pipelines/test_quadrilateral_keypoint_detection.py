# Copyright (c) 2024 PaddlePaddle Authors. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from paddlex import create_pipeline

# 创建四边形关键点检测产线
pipeline = create_pipeline(pipeline="quadrilateral_keypoint_detection")

# 基本预测示例
output = pipeline.predict(
    "./test_samples/keypoint_detection_001.jpg",
    det_threshold=0.5
)

# 不同阈值的预测示例
# output = pipeline.predict(
#     "./test_samples/keypoint_detection_001.jpg",
#     det_threshold=0.3
# )

# 处理多张图片
# output = pipeline.predict([
#     "./test_samples/keypoint_detection_001.jpg",
#     "./test_samples/keypoint_detection_002.jpg"
# ], det_threshold=0.5)

# 输出结果
for res in output:
    print("=" * 50)
    print("四边形关键点检测结果:")
    res.print()
    print(f"检测到的目标数量: {len(res['boxes'])}")
    
    # 保存结果图片和JSON
    res.save_to_img("./output/")
    res.save_to_json("./output/")
    
    # 打印详细的关键点信息
    for i, box in enumerate(res['boxes']):
        print(f"\n目标 {i+1}:")
        print(f"  检测框: {box['coordinate']}")
        print(f"  检测分数: {box['det_score']:.3f}")
        print(f"  关键点分数: {box['kpt_score']:.3f}")
        print(f"  关键点坐标: {box['keypoints']}")
        
        # 检查是否为四边形（4个关键点）
        if len(box['keypoints']) >= 4:
            print("  四边形关键点:")
            print(f"    左上角: ({box['keypoints'][0][0]:.1f}, {box['keypoints'][0][1]:.1f})")
            print(f"    右上角: ({box['keypoints'][1][0]:.1f}, {box['keypoints'][1][1]:.1f})")
            print(f"    右下角: ({box['keypoints'][2][0]:.1f}, {box['keypoints'][2][1]:.1f})")
            print(f"    左下角: ({box['keypoints'][3][0]:.1f}, {box['keypoints'][3][1]:.1f})")

print("\n四边形关键点检测完成！结果已保存到 ./output/ 目录")