# 基于 Python 3.9 Slim
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装依赖
# 使用国内源加速
RUN pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
RUN pip install flask-cors gunicorn -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制后端代码
COPY . .

# 暴露端口
EXPOSE 5000

# 使用 Gunicorn 启动生产级服务
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]



