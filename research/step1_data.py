
import os
import pandas as pd
import numpy as np
import subprocess
import sys
from pathlib import Path

# 获取项目根目录
project_root = Path(__file__).parents[1]

# 1. 下载 CSV 数据
# 按照建议，我们使用 qlib/scripts/get_data.py 脚本来下载数据
csv_path = (project_root / "qlib_data/csv_data/cn_data").expanduser()
get_data_script = project_root / "qlib/scripts/get_data.py"
dump_bin_script = project_root / "qlib/scripts/dump_bin.py"

if not csv_path.exists():
    print(f"正在通过脚本 {get_data_script} 下载 CSV 数据...")
    # 构造命令: python qlib/scripts/get_data.py download_data --file_name csv_data_cn.zip --target_dir ...
    cmd = [
        sys.executable,
        str(get_data_script),
        "download_data",
        "--file_name", "csv_data_cn.zip",
        "--target_dir", str(csv_path),
        "--delete_old", "False"
    ]
    subprocess.run(cmd, check=True)
else:
    print(f"CSV 数据已存在: {csv_path}")

# 2. 准备 Qlib 二进制格式存储路径
qlib_dir = Path("~/.qlib/qlib_data/my_custom_data").expanduser()
qlib_dir.mkdir(parents=True, exist_ok=True)

# 3. 将 CSV 转换成 Qlib 二进制格式
# 我们改用 subprocess 调用 dump_bin.py 脚本，这样更符合工程规范且避免了 ModuleNotFoundError
print(f"正在转换数据到: {qlib_dir}")

cmd = [
    sys.executable,
    str(dump_bin_script),
    "dump_all",
    "--data_path", str(csv_path),
    "--qlib_dir", str(qlib_dir),
    "--freq", "day",
    "--max_workers", "4",
    "--date_field_name", "date",
    "--symbol_field_name", "symbol",
    "--exclude_fields", "date,symbol"
]

subprocess.run(cmd, check=True)

print("数据转换完成！")
print(f"现在你可以使用 qlib.init(provider_uri='{qlib_dir}') 来加载你的数据了。")
