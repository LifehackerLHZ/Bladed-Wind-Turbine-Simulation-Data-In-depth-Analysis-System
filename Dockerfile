# 第一阶段：构建阶段
FROM node:14 AS builder

WORKDIR /app

# 复制 package.json 并安装依赖
COPY package*.json ./
# 使用淘宝源加速
RUN npm install --registry=https://registry.npmmirror.com --legacy-peer-deps

# 复制源码
COPY . .

# 构建生产环境代码
RUN npm run build

# 第二阶段：生产环境
FROM nginx:alpine

# 复制构建好的文件到 Nginx 目录
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制自定义 Nginx 配置
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]



