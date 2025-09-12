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

from .dataset_checker import KeypointDatasetChecker
from .evaluator import KeypointEvaluator
from .exportor import KeypointExportor
from .trainer import KeypointTrainer

# 四边形关键点检测模型已合并到keypoint_detection模块
from ..quadrilateral_keypoint_detection.dataset_checker import QuadrilateralKeypointDatasetChecker
from ..quadrilateral_keypoint_detection.evaluator import QuadrilateralKeypointEvaluator
from ..quadrilateral_keypoint_detection.exportor import QuadrilateralKeypointExportor
from ..quadrilateral_keypoint_detection.trainer import QuadrilateralKeypointTrainer