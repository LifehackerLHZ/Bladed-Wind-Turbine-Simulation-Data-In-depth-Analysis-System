from flask import Flask, jsonify
import pandas as pd
import os

# 创建 Flask 应用
app = Flask(__name__)

# 文件路径定义（与 MATLAB 代码一致）
data_dir = './output'  # 替换为实际文件路径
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

# 提取时间序列和变量数据
def extract_time_series(dataframe, time_col):
    x_value = dataframe[time_col].dropna().astype(str).tolist()
    y_values = {}
    for column in dataframe.columns:
        if column != time_col:
            y_values[column] = dataframe[column].dropna().astype(str).tolist()
    return x_value, y_values

@app.route("/timePlot", methods=["GET"])
def get_timeseries_data():
    response = {"code": 200, "bladeDatas": []}

    # 加载时间列（大类1中的 `Time_from_start_of_simulation` 用作横坐标）
    time_file_path = os.path.join(data_dir, file_names[0])
    try:
        time_df = pd.read_excel(time_file_path)
        time_col = "Time_from_start_of_simulation"
        x_value = time_df[time_col].dropna().astype(str).tolist()
    except Exception as e:
        return jsonify({"code": 500, "message": f"加载时间列失败: {e}"})

    # 遍历所有表格文件，提取变量数据
    for i, file_name in enumerate(file_names, start=1):
        file_path = os.path.join(data_dir, file_name)
        try:
            if not os.path.exists(file_path):
                print(f"文件 {file_path} 不存在，跳过...")
                continue

            # 加载表格文件
            df = pd.read_excel(file_path)
            
            # 当前分类名称
            parent_name = parent_names.get(i, f"第{i}大类数据")

            # 提取变量数据（横坐标统一为大类1的时间列）
            _, y_values = extract_time_series(df, time_col)

            # 添加到响应
            response["bladeDatas"].append({
                "parent_name": parent_name,
                "xValue": x_value,
                "yValue": y_values
            })

        except Exception as e:
            print(f"处理文件 {file_path} 时出错: {e}")
            continue

    return jsonify(response)

# 启动服务
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
