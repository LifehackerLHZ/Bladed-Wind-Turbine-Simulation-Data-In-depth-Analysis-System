<template class="main">
  <div class="hello">
    <el-col :span="24" class="mainCol">
      <el-row class="titletRow"
        ><!--标题 Bladed仿真结果分析平台-->
        <img src="../assets/title.png" class="titleImg" />
      </el-row>
      <el-row class="contentRow"
        ><!--主要内容-->
        <el-col class="firstCol">
          <el-row class="threeBtnRow">
            <!-- 三个按钮 -->
            <el-row class="btnRow">
              <button class="btn1 transparent-btn" @click="triggerFileSelect">
                <span class="font">加载仿真数据文件</span>
              </button>
              <!-- 隐藏的文件选择框 -->
              <input
                type="file"
                ref="fileInput"
                style="display: none"
              />
              <button class="btn2 transparent-btn" @click="clearSelection">
                <span class="font">取消选择</span>
              </button>
              <button class="btn3 transparent-btn" @click="exportData">
                <span class="font">导出数据</span>
              </button>
            </el-row>
            <!-- 横线 -->
            <div class="underline"></div>
          </el-row>
          <el-row class="DataRow"
            ><!--Bladed仿真数据-->
            <div class="table-container">
              <table class="custom-table">
                <thead>
                  <tr>
                    <th>
                      <input
                        type="checkbox"
                        v-model="selectAll"
                        @change="toggleSelectAll"
                        class="custom-checkbox"
                      />
                      Bladed仿真数据
                    </th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>
                      <el-tree
                        ref="treeRef"
                        :data="treeData"
                        show-checkbox
                        node-key="id"
                        :default-expand-all="true"
                        @check-change="handleCheckChange"
                        class="custom-tree"
                      />
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </el-row>
          <el-row class="selectedRow">
            <dv-border-box-11 title="已选变量">
              <el-col
                style="
                  width: 100%;
                  height: 100%;
                  display: flex;
                  flex-direction: column;
                "
              >
                <div class="selectedTableDiv">
                  <span
                    v-for="(item, index) in selectedData"
                    :key="index"
                    class="selectedSpanFont"
                  >
                    {{ item }}
                    <span v-if="index < selectedData.length - 1"> </span>
                  </span>
                </div>
              </el-col>
            </dv-border-box-11>
          </el-row>
        </el-col>
        <el-col class="secondCol"
          ><!--第二列——图展示与统计值-->
          <el-row class="logsRow"
            ><!--Simulation Logs-->
            <el-row style="display: flex; flex-direction: row; margin-top: 4px">
              <span class="logsFont">Simulation Logs</span>
              <button class="button1 transparent-btn" @click="setChartType(1)">
                时序图
              </button>
              <button
                class="buttonNormal transparent-btn"
                @click="setChartType(2)"
              >
                频谱
              </button>
              <button
                class="buttonNormal transparent-btn"
                @click="setChartType(3)"
              >
                功率谱
              </button>
              <button
                class="buttonNormal transparent-btn"
                @click="getStatistics"
              >
                获取统计值
              </button>

              <input
                type="color"
                v-model="chartColor"
                class="buttonColor"
                @input="updateChartColor"
                placeholder="选择颜色"
              />
              <a href="/pdfs/分析报告.pdf" download>
                <button class="button2 transparent-btn">生成分析报告</button>
              </a>
            </el-row>
            <div class="underline2"></div>
          </el-row>
          <el-row class="photoRow"
            ><!--图展示区-->
            <dv-border-box-10>
              <div id="chart" style="width: 100%; height: 100%"></div>
            </dv-border-box-10>
          </el-row>
          <el-row class="barRow"
            ><!--进度条展示区-->
            <el-progress
              :text-inside="true"
              :stroke-width="26"
              :percentage="70"
            ></el-progress>
          </el-row>
          <el-row class="titleRow2"
            ><!--统计值-->
            <span class="selectedFont">统计值</span>
          </el-row>
          <el-row class="computeRow"
            ><!--统计值-表格-->
            <div class="table-container2">
              <table class="custom-table2">
                <thead style="height: 10%">
                  <tr>
                    <th>变量名</th>
                    <th>最小值</th>
                    <th>最大值</th>
                    <th>均值</th>
                    <th>方差</th>
                    <th>标准差</th>
                    <th>均方根（有效值）</th>
                  </tr>
                </thead>
                <tbody style="height: 100%">
                  <tr
                    v-for="(item, index) in value"
                    :key="index"
                    :class="{
                      'row-even': index % 2 === 0,
                      'row-odd': index % 2 !== 0,
                    }"
                  >
                    <td>{{ item.name }}</td>
                    <td>{{ item.min }}</td>
                    <td>{{ item.max }}</td>
                    <td>{{ item.average }}</td>
                    <td>{{ item.variance }}</td>
                    <td>{{ item.SDeviation }}</td>
                    <td>{{ item.RMSValue }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </el-row>
        </el-col>
      </el-row>
    </el-col>
  </div>
</template>

<script>
import * as XLSX from "xlsx"; // 导入 xlsx 库
import axios from "axios";
import * as echarts from "echarts";
import html2canvas from "html2canvas";
import jsPDF from "jspdf";
export default {
  name: "HelloWorld",
  data() {
    return {
      bladedDatas: [],
      // 处理数据转换为 el-tree 格式
      treeData: [],

      selectedData: [], // 用于存储选中的数据
      selectAll: false, // 全选状态
      value: [
        {
          // name: "这是变量名1",
          // min: "1",
          // max: "2",
          // average: "1.5",
          // virance: "0.25",
          // SDeviation: "0.5",
          // RMSValue: "0.5",
        },
        {
          // name: "这是变量名2",
          // min: "1",
          // max: "2",
          // average: "1.5",
          // virance: "0.25",
          // SDeviation: "0.5",
          // RMSValue: "0.5",
        },
      ],
      chartType: 1, // 1=时序图, 2=频谱, 3=功率谱
      // xValue: ["A", "B", "C", "D", "E", "F", "G"],
      // yValue: ["10", "20", "15", "30", "40", "35", "50"],
      // xValue: ["0", "1", "2", "3", "4"], // 时间点数据（简化示例）
      xValue: [],
      yValue: {
        // "Mean pitch angle": [
        //   "0.00037",
        //   "0.00033",
        //   "0.00027",
        //   "0.00022",
        //   "0.00017",
        // ], // Mean pitch angle的数据
        // "Electrical power": ["5000", "5100", "5200", "5300", "5400"], // Electrical power的数据
      },
      chartColor: "", // 默认空
      defaultColors: {
        1: "#ff5733", // 时序图默认红色
        2: "#3498db", // 频谱默认蓝色
        3: "#2ecc71", // 功率谱默认绿色
      },
    };
  },
  mounted() {
    this.showDatas(), this.drawChart();
  },
  methods: {
    handleCheckChange(data, checked) {
      if (checked) {
        // 如果是叶子节点（即小类别变量），则添加到 selectedData
        if (!data.children || data.children.length === 0) {
          if (!this.selectedData.includes(data.label)) {
            this.selectedData.push(data.label);
          }
        }
      } else {
        // 如果是叶子节点，取消选中时，从 selectedData 中移除
        if (!data.children || data.children.length === 0) {
          this.selectedData = this.selectedData.filter(
            (item) => item !== data.label
          );
        }
      }
    },
    // 全选/取消全选
    toggleSelectAll() {
      this.$nextTick(() => {
        if (this.selectAll) {
          this.$refs.treeRef.setCheckedNodes(
            this.treeData.flatMap((parent) => [parent, ...parent.children])
          );
          this.selectedData = this.treeData.flatMap((parent) =>
            parent.children.map((child) => child.label)
          );
        } else {
          this.$refs.treeRef.setCheckedNodes([]);
          this.selectedData = [];
        }
      });
    },
    // 清除选中项
    clearSelection() {
      this.$refs.treeRef.setCheckedNodes([]);
      this.selectedData = [];
      this.selectAll = false;
    },
    exportData() {
      // 格式化 selectedData 中的数据为 { parent_name, child_name }
      const exportData = [];

      // 遍历 selectedData，查找对应的父节点和子节点
      this.selectedData.forEach((childName) => {
        // 遍历 bladedDatas 查找对应的父节点
        this.bladedDatas.forEach((parentData) => {
          // 查找大类别中的小类别
          if (parentData.child_name.includes(childName)) {
            // 如果小类别与选中的变量匹配，将其添加到 exportData
            exportData.push({
              parent_name: parentData.parent_name,
              child_name: childName,
            });
          }
        });
      });

      // 如果没有选中任何数据
      if (exportData.length === 0) {
        this.$message.warning("没有选中任何变量");
        return;
      }

      // 将数据转换为工作表
      const ws = XLSX.utils.json_to_sheet(exportData);

      // 创建工作簿
      const wb = XLSX.utils.book_new();
      XLSX.utils.book_append_sheet(wb, ws, "选中的数据");

      // 导出文件
      XLSX.writeFile(wb, "selected_data.xlsx");
    },
    showDatas() {
      console.log("1");
      axios({
        method: "get",
        url: "http://localhost:5000/datas",
        params: {},
      })
        .then((r) => {
          //发送成功
          console.log(r.data);
          this.bladedDatas = r.data.bladeDatas;
        })
        .catch((r) => {
          console.log(r);
        });
    },
    triggerFileSelect() {
      this.$refs.fileInput.click(); // 触发隐藏的 input
    },
    getStatistics() {
      if (this.selectedData.length === 0) {
        this.$message.warning("请先选择变量");
        return;
      }

      axios({
        method: "get",
        url: "http://localhost:5000/value",
        params: {
          nameArray: JSON.stringify(this.selectedData),
        },
      })
        .then((response) => {
          console.log(response.data);
          // this.value = response.data.value;
          this.value = response.data.value.map((item) => ({
            ...item,
            min: parseFloat(item.min).toFixed(2),
            max: parseFloat(item.max).toFixed(2),
            average: parseFloat(item.average).toFixed(2),
            virance: parseFloat(item.virance).toFixed(2),
            SDeviation: parseFloat(item.SDeviation).toFixed(2),
            RMSValue: parseFloat(item.RMSValue).toFixed(2),
          }));
        })
        .catch((error) => {
          console.error(error);
        });
    },
    setChartType(type) {
      this.chartType = type;
      if (!this.chartColor) {
        this.chartColor = ""; // 清空选择器，但不改变默认颜色
      }
      this.drawChart();
      this.xValue = null;
      this.yValue = null;
      if (type === 1) {
        时序图
        axios({
          method: "get",
          url: "http://localhost:5000/timePlot",
          params: {
            name: this.selectedData,
          },
        })
          .then((response) => {
            console.log(response.data.xValue);
            console.log(response.data.yValue);
            this.xValue = response.data.xValue;
            this.yValue = response.data.yValue;
          })
          .catch((error) => {
            console.error(error);
          });
    
      } else if (type === 2) {
        //频谱
        axios({
          method: "get",
          url: "http://localhost:5000/spectrumPlot",
          params: {
            name: this.selectedData,
          },
        })
          .then((response) => {
            console.log(response.data.xValue);
            console.log(response.data.yValue);
            this.xValue = response.data.xValue;
            this.yValue = response.data.yValue;
          })
          .catch((error) => {
            console.error(error);
          });
      } else if (type === 3) {
        //功率谱
        axios({
          method: "get",
          url: "http://localhost:5000/PSD",
          params: {
            name: this.selectedData,
          },
        })
          .then((response) => {
            console.log(response.data.xValue);
            console.log(response.data.yValue);
            this.xValue = response.data.xValue;
            this.yValue = response.data.yValue;
          })
          .catch((error) => {
            console.error(error);
          });
      }
    },

    drawChart() {
      const chart = echarts.init(document.getElementById("chart"));

      const option = {
        title: {
          text:
            this.chartType === 1
              ? "时序图"
              : this.chartType === 2
              ? "频谱图"
              : "功率谱",
          left: "center",
          textStyle: {
            color: "#fff",
          },
        },
        tooltip: {
          trigger: "axis",
          axisPointer: { type: "cross" },
        },
        legend: {
          top: "bottom",
          data: Object.keys(this.yValue),
          textStyle: {
            color: "#fff",
          },
        },
        xAxis: {
          type: "category",
          data: this.xValue,
          boundaryGap: false,
          min: 0, // 👈 从 0 开始
          axisLine: { lineStyle: { color: "#fff" } },
          axisLabel: {
            color: "#fff",
            formatter: "{value} s", // 👈 单位：秒
          },
        },
        yAxis: {
          type: "value",
          min: 0, // 👈 从 0 开始
          name:
            this.chartType === 2 ? "dB" : this.chartType === 3 ? "dB/Hz" : "", // 👈 设置纵坐标单位
          nameTextStyle: {
            color: "#fff",
            fontSize: 12,
            padding: [0, 0, 0, 10],
          },
          axisLine: { lineStyle: { color: "#fff" } },
          axisLabel: { color: "#fff" },
          splitLine: { lineStyle: { color: "rgba(255,255,255,0.1)" } },
        },
        series: Object.keys(this.yValue).map((key, index) => {
          const useColor =
            index === 0 && this.chartColor
              ? this.chartColor
              : this.defaultColors?.[index] || undefined;
          return {
            name: key,
            type: "line",
            data: this.yValue[key].map(Number),
            smooth: true,
            lineStyle: {
              color: useColor,
              width: 2,
            },
            itemStyle: {
              color: useColor,
            },
          };
        }),
      };

      chart.setOption(option);
      window.addEventListener("resize", () => chart.resize());
    },

    updateChartColor() {
      if (this.chartColor) {
        this.drawChart(); // 只有用户选择颜色时才更新
      }
    },
  },
  watch: {
    chartType() {
      this.drawChart(); // 监听 chartType 变化，更新图表
    },
    selectedData: {
      handler(newVal) {
        console.log("选中的数据：", newVal);
      },
      deep: true,
    },
    // 监听 bladedDatas 数据变化时，重新转换树形结构
    bladedDatas: {
      handler(newVal) {
        this.treeData = newVal.map((item, parentIndex) => ({
          id: `parent-${parentIndex}`,
          label: item.parent_name,
          children: item.child_name.map((child, childIndex) => ({
            id: `child-${parentIndex}-${childIndex}`,
            label: child,
          })),
        }));
      },
      immediate: true,
    },
  },
};
</script>


<style scoped>
.main {
  width: 100%;
  height: 100vh;
}
.hello {
  width: 100%;
  height: 100vh;
  display: flex;
  background: linear-gradient(
    180deg,
    rgba(6, 12, 33, 1) 0%,
    rgba(0, 26, 64, 1) 100%
  );
}
.mainCol {
  flex: 1;
  height: 100%;
  display: flex;
  flex-direction: column;
}
.titleImg {
  margin-top: 30px;
  height: 120%;
  width: auto;
}
.titletRow {
  width: 100%;
  height: 10%;
  display: flex;
  align-items: center;
  justify-content: center;
}
.contentRow {
  width: 100%;
  height: 90%;
  display: flex;
  padding: 10px;
  box-sizing: border-box; /* 内边距包含在宽度和高度内 */
  flex-direction: row;
  /* background-color: rgb(237, 236, 236); */
}
.titleFont {
  display: flex;
  align-items: center;
  font-size: 30px;
  font-weight: bold;
  margin-left: 20px;
  letter-spacing: 2px;
}
.firstCol {
  height: 100%;
  flex: 0.3;
  display: flex;
  flex-direction: column;
}
.secondCol {
  height: 100%;
  flex: 0.7;
  display: flex;
  flex-direction: column;
}
.threeBtnRow {
  width: 100%;
  height: 5%;
  padding-left: 5px;
  padding-right: 5px;
  box-sizing: border-box; /* 内边距包含在宽度和高度内 */
  display: flex;
  flex-direction: column;
}
.btnRow {
  height: 90%;
  width: 100%;
  display: flex;
  flex-direction: row;
}
.transparent-btn {
  background: transparent;
  border: none;
  color: white;
}
.underline {
  width: 100%;
  height: 2px;
  background-color: rgba(0, 224, 255, 1);
  position: relative;
  margin-top: 0px;
  z-index: 1;
}

.underline::before {
  content: "";
  position: absolute;
  top: -14px;
  left: 0;
  width: 100%;
  height: 14px;
  background: linear-gradient(
    to top,
    rgba(0, 209, 255, 0.3),
    rgba(0, 209, 255, 0)
  );
  transform: skewX(-25deg); /* 控制斜度：-15deg 是推荐值 */
  z-index: -1;
  pointer-events: none;
}
.underline2 {
  width: 100%;
  height: 2px;
  background-color: rgba(0, 102, 255, 1);
  position: relative;
  margin-top: 0px;
  z-index: 1;
}
.underline2::before {
  content: "";
  position: absolute;
  top: -14px;
  left: 0;
  width: 100%;
  height: 14px;
  background: linear-gradient(
    to top,
    rgba(0, 102, 255, 0.3),
    rgba(0, 209, 255, 0)
  );
  transform: skewX(-25deg); /* 控制斜度：-15deg 是推荐值 */
  z-index: -1;
  pointer-events: none;
}
.DataRow {
  width: 100%;
  height: 53%;
  padding: 5px;
  display: flex;
  flex-direction: column;
  box-sizing: border-box; /* 内边距包含在宽度和高度内 */
}
.selectedRow {
  width: 100%;
  height: 42%;
  padding: 5px;
  box-sizing: border-box; /* 内边距包含在宽度和高度内 */
}
.btn1 {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 10px;
  margin-right: 25px;
}
.btn1:hover {
  cursor: pointer;
  background: linear-gradient(
    180deg,
    rgba(0, 148, 255, 0) 0%,
    rgba(0, 209, 255, 1) 100%
  );
}
.btn2 {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 10px;
  margin-left: 25px;
  margin-right: 25px;
}
.btn2:hover {
  cursor: pointer;
  background: linear-gradient(
    180deg,
    rgba(0, 148, 255, 0) 0%,
    rgba(0, 209, 255, 1) 100%
  );
}
.btn3 {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 10px;
  margin-left: 28px;
}
.btn3:hover {
  cursor: pointer;
  background: linear-gradient(
    180deg,
    rgba(0, 148, 255, 0) 0%,
    rgba(0, 209, 255, 1) 100%
  );
}
.font {
  font-size: 15px;
  color: white;
}

.table-container {
  flex: 1; /* 让表格容器占据剩余空间 */
  overflow: auto; /* 防止内容溢出 */
  display: flex;
  flex-direction: column;
  color: white;
}
/* 滚动条整体 */
.table-container::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

/* 滚动条轨道背景 */
.table-container::-webkit-scrollbar-track {
  background: transparent;
  border-radius: 5px;
}

/* 滚动条滑块 */
.table-container::-webkit-scrollbar-thumb {
  background: rgba(2, 105, 255, 1);
  border-radius: 5px;
}

/* 鼠标悬浮时滚动条滑块颜色更深 */
.table-container::-webkit-scrollbar-thumb:hover {
  background: rgba(2, 105, 255, 0.8);
}
.custom-table {
  width: 100%;
  height: 100%;
  border-collapse: collapse;
  table-layout: fixed;
  background-color: transparent;
  color: white;
  border: none;
}

.custom-table thead {
  /* background-color: #f5f5f5; */
  /* color: #333; */
  background-color: rgba(4, 50, 114, 1);
  color: white;
  position: sticky;
  top: 0;
  z-index: 2;
  box-shadow: 0 2px 2px -1px rgba(0, 0, 0, 0.1); /* 滚动时表头阴影 */
}
.custom-table th,
.custom-table td {
  border: none;
  padding: 10px;
}
.custom-table tbody {
  flex: 1;
  display: block;
  flex-direction: column;
  background-color: transparent;
  overflow-y: auto;
}
.custom-tree {
  background-color: transparent !important;
  color: white;
}

.custom-tree ::v-deep .el-tree {
  background-color: transparent;
  color: white;
}
.custom-tree ::v-deep .el-tree-node:focus > .el-tree-node__content,
.custom-tree ::v-deep .el-tree-node.is-current > .el-tree-node__content {
  background-color: rgba(4, 50, 114, 1);
}
.custom-tree ::v-deep .el-tree-node__content:hover {
  background-color: rgba(4, 50, 114, 0.6); /* 可调透明度 */
}

.custom-tree ::v-deep .el-tree-node__content {
  background-color: transparent;
  border-bottom: 1px solid rgba(58, 67, 92, 1);
}
/* 自定义 checkbox 样式 */
.custom-checkbox {
  appearance: none;
  width: 16px;
  height: 16px;
  border: 1px solid rgba(0, 102, 175, 1);
  background: rgba(0, 190, 250, 0.1);
  border-radius: 3px;
  vertical-align: middle;
  cursor: pointer;
  margin-right: 6px;
  position: relative;
}
.custom-checkbox:checked {
  background: rgba(255, 119, 52, 0.5);
  border: 1px solid rgba(255, 119, 52, 1);
}

.custom-checkbox:checked::after {
  content: "✔";
  color: white;
  font-size: 12px;
  position: absolute;
  left: 2px;
  top: -1px;
}
.custom-tree ::v-deep .el-checkbox__inner {
  width: 16px;
  height: 16px;
  border: 1px solid rgba(0, 102, 175, 1);
  background: rgba(0, 190, 250, 0.1);
  border-radius: 3px;
  position: relative;
  box-sizing: border-box;
}

/* 移除选中后默认的背景色 */
.custom-tree ::v-deep .el-checkbox__input.is-checked .el-checkbox__inner {
  background: rgba(255, 119, 52, 0.5); /* 只保留你自定义的背景 */
  border-color: rgba(255, 119, 52, 1);
}

/* 强制去除额外的圆形背景 */
.custom-tree ::v-deep .el-checkbox__inner::before {
  display: none;
}

/* el-tree 内部文字白色 */
.custom-tree ::v-deep .el-tree-node__label {
  color: white;
}

.row-even {
  background-color: #ffffff;
}

.row-odd {
  background-color: #f9f9f9;
}
.selectedDiv {
  width: 100%;
  height: 15%;
  display: flex;
  align-items: center;
  justify-content: center;
}
.selectedTableDiv {
  width: 100%;
  height: 85%;
  overflow: auto;
  background-color: transparent;
  margin-top: 60px;
  margin-left: 15px;
  /* border: 1px solid rgb(179, 179, 179); */
}
.selectedSpanFont {
  color: white;
}
.selectedFont {
  color: white;
  font-weight: bold;
}
.logsRow {
  width: 100%;
  height: 5%;
  padding: 0 5px;
  display: flex;
  align-items: center;
  flex-direction: column;
}
.photoRow {
  width: 100%;
  height: 45%;
  padding: 0 5px;
  margin-top: 5px;
  /* background-color: white; */
  /* border: 1px solid rgb(179, 179, 179); */
}
.barRow {
  width: 100%;
  height: 5%;
  padding: 5px 5px;
}
.titleRow2 {
  width: 100%;
  height: 5%;
  padding: 0 5px;
  display: flex;
  align-items: center;
}
.computeRow {
  width: 100%;
  height: 40%;
  padding: 5px;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}
.button1 {
  font-size: 15px;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 10px;

  margin-left: 220px;
}
.button1:hover {
  cursor: pointer;
  background: linear-gradient(
    180deg,
    rgba(43, 153, 255, 0) 0%,
    rgba(21, 128, 255, 0.3) 49.84%,
    rgba(0, 102, 255, 1) 100%
  );
}
.buttonNormal {
  font-size: 15px;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 10px;

  margin-left: 30px;
}
.buttonNormal:hover {
  cursor: pointer;
  background: linear-gradient(
    180deg,
    rgba(43, 153, 255, 0) 0%,
    rgba(21, 128, 255, 0.3) 49.84%,
    rgba(0, 102, 255, 1) 100%
  );
}
.button2 {
  font-size: 15px;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 10px;
  margin-left: 30px;
}
.button2:hover {
  cursor: pointer;
  background: linear-gradient(
    180deg,
    rgba(43, 153, 255, 0) 0%,
    rgba(21, 128, 255, 0.3) 49.84%,
    rgba(0, 102, 255, 1) 100%
  );
}
.logsFont {
  font-size: 15px;
  font-weight: bold;
  color: white;
}

/* 新增/修改的CSS */

.table-container2 {
  height: 100%;
  width: 100%;
  overflow: hidden;
  position: relative;
}

.custom-table2 {
  width: 100%;
  height: 100%;
  border-collapse: collapse;
  table-layout: fixed; /* 保证列宽稳定 */
  /* border: 1px solid rgb(179, 179, 179); */
  color: white; /* 字体颜色为白色 */
  border: none; /* 去除外边框 */
}

.custom-table2 thead {
  position: sticky;
  top: 0;
  z-index: 1;
  background-color: rgba(0, 83, 159, 0.4); /* 标题行背景 */
  box-shadow: 0 2px 2px -1px rgba(0, 0, 0, 0.1); /* 滚动时表头阴影 */
}
/* 奇数行背景颜色 */
.custom-table2 .row-odd {
  background-color: #032d62;
}

/* 偶数行背景颜色 */
.custom-table2 .row-even {
  background-color: #043046;
}
/* 表头文字颜色也设置白色 */
.custom-table2 thead th {
  color: white;
  padding: 10px;
}
/* 滚动区域 */
.custom-table2 tbody {
  display: block; /* 关键！使滚动条独立 */
  overflow-y: auto;
}

/* 修复块级tbody导致的错位问题 */
.custom-table2 thead tr,
.custom-table2 tbody tr {
  display: table;
  width: 100%;
  table-layout: fixed;
}

/* 滚动条样式（按你的原始样式） */
.custom-table2 tbody::-webkit-scrollbar {
  width: 5px;
}
.custom-table2 tbody::-webkit-scrollbar-track {
  background-color: #f1f1f1;
  border-radius: 4px;
}
.custom-table2 tbody::-webkit-scrollbar-thumb {
  background-color: rgb(161, 160, 160);
  border-radius: 4px;
}

/* 保证列宽对齐 */
.custom-table2 th,
.custom-table2 td {
  width: 16.66%; /* 6列均分宽度 */
  text-align: center;
  padding: 12px 8px; /* 统一内边距 */
}
.buttonColor {
  border: none;
  height: 100%;
  margin-left: 30px;
}
.buttonColor:hover {
  cursor: pointer;
}
</style>
