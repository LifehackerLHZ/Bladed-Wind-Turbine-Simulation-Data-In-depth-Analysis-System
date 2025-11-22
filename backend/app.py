from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import numpy as np
import os
import json

app = Flask(__name__)
# 启用跨域支持，允许前端(localhost:5738)访问
CORS(app)

# ---------------- 配置部分 ----------------
# 统一数据目录，使用绝对路径或相对于当前脚本的路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'output')

# 文件名列表
FILE_NAMES = [
    'powprod-v8.$04.xlsx', 'powprod-v8.$05.xlsx', 'powprod-v8.$06.xlsx', 'powprod-v8.$07.xlsx', 'powprod-v8.$08.xlsx',
    'powprod-v8.$14.xlsx', 'powprod-v8.$15.xlsx', 'powprod-v8.$18.xlsx', 'powprod-v8.$22.xlsx', 'powprod-v8.$23.xlsx',
    'powprod-v8.$24.xlsx', 'powprod-v8.$25.xlsx', 'powprod-v8.$26.xlsx', 'powprod-v8.$31.xlsx', 'powprod-v8.$40.xlsx',
    'powprod-v8.$41.xlsx', 'powprod-v8.$56.xlsx', 'powprod-v8.$57.xlsx', 'powprod-v8.$58.xlsx', 'powprod-v8.$101.xlsx',
    'powprod-v8.$150.xlsx'
]

# 大类名称映射
PARENT_NAMES = {
    1: "风机功率数据", 2: "转子和变速箱数据", 3: "电气特性数据", 4: "风况和转子数据",
    5: "叶片俯仰与力矩数据", 6: "风速相关数据", 7: "叶片载荷数据", 8: "叶片偏移数据",
    9: "叶根和轮毂载荷数据", 10: "定子载荷数据", 11: "偏航轴承载荷数据", 12: "塔载荷数据",
    13: "机舱动态数据", 14: "叶片位置数据", 15: "反作用力数据", 16: "叶片力矩详细数据",
    17: "支持结构偏移数据", 18: "支持结构速度数据", 19: "支持结构加速度数据",
    20: "控制系统算法数据", 21: "结构振动模式数据"
}

# ---------------- 辅助函数 ----------------

def get_file_path(file_name):
    return os.path.join(DATA_DIR, file_name)

def extract_time_series(dataframe, time_col, selected_vars=None):
    """
    提取时间序列数据
    :param selected_vars: 如果提供，只提取这些变量的数据
    """
    # 确保时间列存在
    if time_col not in dataframe.columns:
        return [], {}
        
    x_value = dataframe[time_col].dropna().astype(str).tolist()
    y_values = {}
    
    for column in dataframe.columns:
        if column == time_col:
            continue
        # 如果指定了变量名，且当前列不在被选变量中，则跳过
        if selected_vars and column not in selected_vars:
            continue
            
        y_values[column] = dataframe[column].dropna().astype(str).tolist()
            
    return x_value, y_values

def compute_statistics(dataframe, parent_name, selected_vars=None):
    """
    计算统计值
    :param selected_vars: 如果提供，只计算这些变量
    """
    stats = []
    for column in dataframe.columns:
        # 过滤非选定变量
        if selected_vars and column not in selected_vars:
            continue
            
        try:
            # 尝试转换为数值
            values = pd.to_numeric(dataframe[column], errors="coerce").dropna()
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
            print(f"Column error {column}: {e}")
    return stats

# ---------------- API 路由 ----------------

@app.route("/datas", methods=["GET"])
def get_variable_names():
    """获取所有可用变量树结构"""
    response = {"code": 200, "bladeDatas": []}

    for idx, file_name in enumerate(FILE_NAMES, start=1):
        file_path = get_file_path(file_name)
        if not os.path.exists(file_path):
            continue

        try:
            # 只读取表头，提升速度
            df = pd.read_excel(file_path, engine='openpyxl', nrows=0)
            variable_names = df.columns.tolist()
            parent_name = PARENT_NAMES.get(idx, f"第{idx}大类数据")

            response["bladeDatas"].append({
                "parent_name": parent_name,
                "child_name": variable_names
            })
        except Exception as e:
            print(f"Error reading {file_path}: {e}")

    return jsonify(response)

@app.route("/timePlot", methods=["GET"])
def get_timeseries_data():
    """获取时序图数据"""
    # 前端传参可能为 ?name=var1&name=var2 (list) 或 ?name=var1 (string)
    # 根据原前端代码: params: { name: this.selectedData }
    selected_vars = request.args.getlist('name[]') 
    if not selected_vars:
        # 兼容不同的传参方式
        selected_vars = request.args.getlist('name')
        
    # 如果是字符串形式的 JSON 数组 (如 value.py 中的用法)
    if not selected_vars and request.args.get('nameArray'):
         try:
             selected_vars = json.loads(request.args.get('nameArray'))
         except:
             pass

    response = {"code": 200, "bladeDatas": [], "xValue": [], "yValue": {}}

    # 必须先找到时间轴 (通常在第1个文件)
    time_file_path = get_file_path(FILE_NAMES[0])
    if not os.path.exists(time_file_path):
        return jsonify({"code": 500, "message": "基础数据文件缺失"})

    try:
        time_df = pd.read_excel(time_file_path)
        # 假设第一列或特定名为时间列，这里沿用原逻辑
        time_col = "Time_from_start_of_simulation"
        if time_col not in time_df.columns:
            # 如果没找到指定时间列，默认取第一列作为时间
            time_col = time_df.columns[0]
            
        x_value = time_df[time_col].dropna().astype(str).tolist()
        response["xValue"] = x_value
    except Exception as e:
        return jsonify({"code": 500, "message": f"时间列读取失败: {e}"})

    # 遍历文件查找选中变量的数据
    # 优化：如果 selected_vars 为空，是否返回所有？通常不建议，数据量太大。
    # 这里假设只返回选中的。
    
    all_y_values = {}

    for idx, file_name in enumerate(FILE_NAMES, start=1):
        file_path = get_file_path(file_name)
        if not os.path.exists(file_path):
            continue
            
        try:
            # 简单优化：先读表头看变量是否在文件里
            header_df = pd.read_excel(file_path, nrows=0)
            cols_in_file = [c for c in header_df.columns if c in selected_vars]
            
            if not cols_in_file:
                continue
                
            # 读全量数据
            df = pd.read_excel(file_path)
            
            # 提取
            for col in cols_in_file:
                 all_y_values[col] = df[col].dropna().astype(str).tolist()

        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            
    response["yValue"] = all_y_values
    return jsonify(response)

# 复用 /timePlot 的逻辑给 /spectrumPlot 和 /PSD，暂时返回相同结构
# 实际业务中可能需要进行 FFT 变换等，这里先做通
@app.route("/spectrumPlot", methods=["GET"])
def get_spectrum_data():
    return get_timeseries_data()

@app.route("/PSD", methods=["GET"])
def get_psd_data():
    return get_timeseries_data()


@app.route("/value", methods=["GET"])
def get_statistics_data():
    """获取统计值"""
    # 解析参数
    selected_vars = []
    name_array_str = request.args.get('nameArray')
    if name_array_str:
        try:
            selected_vars = json.loads(name_array_str)
        except:
            pass
            
    if not selected_vars:
        selected_vars = request.args.getlist('name[]')

    response = {"code": 200, "value": []}

    for idx, file_name in enumerate(FILE_NAMES, start=1):
        file_path = get_file_path(file_name)
        if not os.path.exists(file_path):
            continue
            
        try:
            # 检查列
            header_df = pd.read_excel(file_path, nrows=0)
            cols_in_file = [c for c in header_df.columns if c in selected_vars]
            
            if not cols_in_file:
                continue

            df = pd.read_excel(file_path)
            parent_name = PARENT_NAMES.get(idx, f"第{idx}大类数据")
            
            stats = compute_statistics(df, parent_name, selected_vars=cols_in_file)
            response["value"].extend(stats)

        except Exception as e:
            print(f"Stats error {file_path}: {e}")

    return jsonify(response)

if __name__ == "__main__":
    print(f"Data Directory: {DATA_DIR}")
    app.run(host="0.0.0.0", port=5000, debug=True)



