from flask import Flask, jsonify
import pandas as pd
import numpy as np
import os

# 创建Flask应用
app = Flask(__name__)

# 文件路径及变量名定义（与MATLAB代码一致）
data_dir = './c'  # 替换为实际路径
file_names = [
    'powprod-v8.$04.xlsx', 'powprod-v8.$05.xlsx', 'powprod-v8.$06.xlsx', 'powprod-v8.$07.xlsx', 'powprod-v8.$08.xlsx',
    'powprod-v8.$14.xlsx', 'powprod-v8.$15.xlsx', 'powprod-v8.$18.xlsx', 'powprod-v8.$22.xlsx', 'powprod-v8.$23.xlsx',
    'powprod-v8.$24.xlsx', 'powprod-v8.$25.xlsx', 'powprod-v8.$26.xlsx', 'powprod-v8.$31.xlsx', 'powprod-v8.$40.xlsx',
    'powprod-v8.$41.xlsx', 'powprod-v8.$56.xlsx', 'powprod-v8.$57.xlsx', 'powprod-v8.$58.xlsx', 'powprod-v8.$101.xlsx',
    'powprod-v8.$150.xlsx'
]

parent_names = {
    1: "风机功率数据",
    2: "转子和变速箱数据",
    3: "电气特性数据",
    4: "风况和转子数据",
    5: "叶片俯仰与力矩数据",
    6: "风速相关数据",
    7: "叶片载荷数据",
    8: "叶片偏移数据",
    9: "叶根和轮毂载荷数据",
    10: "定子载荷数据",
    11: "偏航轴承载荷数据",
    12: "塔载荷数据",
    13: "机舱动态数据",
    14: "叶片位置数据",
    15: "反作用力数据",
    16: "叶片力矩详细数据",
    17: "支持结构偏移数据",
    18: "支持结构速度数据",
    19: "支持结构加速度数据",
    20: "控制系统算法数据",
    21: "结构振动模式数据"
}

# 定义统计值计算函数
def compute_statistics(dataframe, parent_name):
    stats = []
    for column in dataframe.columns:
        try:
            values = pd.to_numeric(dataframe[column], errors="coerce").dropna()  # 转换为数值型并过滤掉空值
            if len(values) == 0:
                continue
            statistics = {
                "name": column,
                "min": str(values.min()),
                "max": str(values.max()),
                "average": str(values.mean()),
                "variance": str(values.var()),
                "SDeviation": str(values.std()),
                "RMSValue": str(np.sqrt(np.mean(values**2))),
                "parent_name": parent_name
            }
            stats.append(statistics)
        except Exception as e:
            print(f"处理列 {column} 时出错: {e}")
    return stats

# 定义API路由，返回统计值
@app.route("/value", methods=["GET"])
def get_statistics():
    response = {"code": 200, "value": []}

    # 打印调试信息
    print("开始加载数据文件并计算统计值...")

    # 遍历所有文件
    for i, file_name in enumerate(file_names, start=1):
        file_path = os.path.join(data_dir, file_name)
        try:
            # 文件存在检查
            if not os.path.exists(file_path):
                print(f"文件 {file_path} 不存在，跳过...")
                continue

            # 加载表格数据
            print(f"加载文件: {file_path}")
            df = pd.read_excel(file_path)
            
            # 获取大类名称
            parent_name = parent_names.get(i, f"第{i}大类数据")

            # 打印文件中的列信息（调试用）
            print(f"文件 {file_name} 的列名: {df.columns.tolist()}")

            # 计算统计值
            statistics = compute_statistics(df, parent_name)

            # 添加到返回值中
            response["value"].extend(statistics)

        except Exception as e:
            print(f"处理文件 {file_path} 时出现错误: {e}")
            continue

    print("加载完毕，返回结果...")
    return jsonify(response)

# 启动服务
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
