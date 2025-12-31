
import qlib
import subprocess
import sys
from pathlib import Path
from qlib.constant import REG_CN
from qlib.utils import init_instance_by_config, flatten_dict
from qlib.workflow import R
from qlib.tests.config import CSI300_GBDT_TASK
import copy

if __name__ == "__main__":
    # 获取项目根目录
    project_root = Path(__file__).parents[1]

    # 1. 初始化 Qlib
    provider_uri = "~/.qlib/qlib_data/cn_data"
    get_data_script = project_root / "qlib/scripts/get_data.py"
    
    # 使用推荐的脚本下载数据
    if not Path(provider_uri).expanduser().exists():
        print(f"正在下载 Qlib 数据到 {provider_uri}...")
        cmd = [
            sys.executable,
            str(get_data_script),
            "qlib_data",
            "--target_dir", provider_uri,
            "--region", "cn",
            "--exists_skip", "True"
        ]
        subprocess.run(cmd, check=True)
    
    qlib.init(provider_uri=provider_uri, region=REG_CN)

    # 2. 准备线性回归模型配置
    linear_model_config = {
        "class": "LinearModel",
        "module_path": "qlib.contrib.model.linear",
        "kwargs": {
            "estimator": "ols",
        },
    }

    # 3. 替换模型并运行工作流
    task = copy.deepcopy(CSI300_GBDT_TASK)
    task["model"] = linear_model_config

    model = init_instance_by_config(task["model"])
    dataset = init_instance_by_config(task["dataset"])

    # 4. 训练与评估
    with R.start(experiment_name="linear_model_workflow"):
        # 训练模型
        model.fit(dataset)
        
        # 这里可以继续后续的预测和分析步骤，与 workflow_by_code.py 一致
        print("线性回归模型训练完成！")
        
        # 简单打印预测结果
        pred = model.predict(dataset)
        print("预测结果示例:")
        print(pred.head())
