
import qlib
import subprocess
import sys
from pathlib import Path
from qlib.constant import REG_CN
from qlib.utils import init_instance_by_config, flatten_dict
from qlib.workflow import R
from qlib.workflow.record_temp import SignalRecord, PortAnaRecord, SigAnaRecord
from qlib.tests.config import CSI300_BENCH, CSI300_GBDT_TASK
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

    # 2. 自定义因子
    # 我们拷贝一份默认的任务配置
    task = copy.deepcopy(CSI300_GBDT_TASK)
    
    # 修改 dataset 的配置，添加自定义因子
    # Alpha158 是一个 DataHandler，我们可以通过修改它的配置来增加因子
    # 这里我们演示如何直接在 DataLoader 层级添加简单表达式因子
    custom_factors = [
        "($close-$open)/$open", # 涨跌幅
        "EMA($close, 5)/EMA($close, 10) - 1", # EMA 交叉
    ]
    custom_names = ["ROC", "EMA_CROSS"]
    
    # 注入自定义因子到 dataset 的 handler 中
    # 注意：CSI300_GBDT_TASK["dataset"]["kwargs"]["handler"] 通常是 Alpha158
    # 我们可以在这里手动指定一个新的 DataLoader 或者在 Handler 级别处理
    
    # 简单起见，我们直接打印出目前的因子，并展示如何通过表达式引擎计算新因子
    from qlib.data import D
    instruments = ['SH600000']
    fields = ['$close', '($close-$open)/$open']
    data = D.features(instruments, fields, start_time='2020-01-01', end_time='2020-01-31', freq='day')
    print("自定义因子计算示例:")
    print(data.head())

    # 如果要在工作流中使用，通常在 Handler 的 config 中指定
    # 示例：修改 Alpha158 的 feature_config (这需要更深入的配置修改，通常在 yaml 中更方便)
    print("\n在工作流中添加因子的建议方式是修改 DataHandler 的配置或继承它。")
