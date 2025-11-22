from flask import Flask, jsonify
import os
import pandas as pd

# 创建 Flask 应用
app = Flask(__name__)

# 修改后的文件夹路径（指向 output 文件夹）
data_dir = './output'  # 根据实际路径调整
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

# 提取所有变量名并返回给 API
@app.route("/datas", methods=["GET"])
def get_variable_names():
    response = {"code": 200, "bladeDatas": []}  # 初始化响应

    for idx, file_name in enumerate(file_names, start=1):
        file_path = os.path.join(data_dir, file_name)

        try:
            if not os.path.exists(file_path):
                print(f"文件 {file_path} 不存在，跳过...")
                continue

            # 加载表格文件并提取变量名
            df = pd.read_excel(file_path, engine='openpyxl')
            variable_names = df.columns.tolist()
            parent_name = parent_names.get(idx, f"第{idx}大类数据")

            # 添加到响应
            response["bladeDatas"].append({
                "parent_name": parent_name,
                "child_name": variable_names
            })

        except Exception as e:
            print(f"处理文件 {file_path} 时出现错误: {e}")
            continue

    return jsonify(response)

# 启动 Flask 服务
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
