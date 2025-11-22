<template>
  <div class="home">
    <div class="main-col">
      <!-- Header -->
      <div class="header-row">
        <img src="../assets/title.png" class="title-img" />
        <span style="color: rgba(255,255,255,0.3); position: absolute; right: 10px; top: 10px; font-size: 12px;">v2.0 Updated</span>
      </div>

      <!-- Main Content -->
      <div class="content-row">
        <!-- Left Column: Data Tree & Selection -->
        <div class="left-col">
          <DataTree 
            :bladedDatas="bladedDatas"
            :selectedData.sync="selectedData"
          />
        </div>

        <!-- Right Column: Charts & Stats -->
        <div class="right-col">
          <!-- Control Bar -->
          <div class="control-bar">
            <span class="logs-font">Simulation Logs</span>
            <button class="btn transparent-btn" @click="setChartType(1)">时序图</button>
            <button class="btn transparent-btn" @click="setChartType(2)">频谱</button>
            <button class="btn transparent-btn" @click="setChartType(3)">功率谱</button>
            <button class="btn transparent-btn" @click="getStatistics">获取统计值</button>
            <input
              type="color"
              v-model="chartColor"
              class="color-picker"
              placeholder="选择颜色"
            />
            <a href="/pdfs/分析报告.pdf" download>
              <button class="btn transparent-btn">生成分析报告</button>
            </a>
          </div>
          <div class="underline-blue"></div>

          <!-- Chart Area -->
          <div class="chart-area" v-loading="loading" element-loading-text="数据加载中..." element-loading-background="rgba(0, 0, 0, 0.7)">
             <dv-border-box-10>
                <ChartDisplay 
                  :xValue="xValue"
                  :yValue="yValue"
                  :chartType="chartType"
                  :chartColor="chartColor"
                />
             </dv-border-box-10>
          </div>

          <!-- Stats Table -->
          <div class="stats-area" v-loading="loadingStats" element-loading-text="统计值计算中..." element-loading-background="rgba(0, 0, 0, 0.7)">
            <StatsTable :data="statsData" />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from "axios";
import DataTree from "@/components/data/DataTree";
import ChartDisplay from "@/components/charts/ChartDisplay";
import StatsTable from "@/components/tables/StatsTable";

export default {
  name: "HomeView",
  components: {
    DataTree,
    ChartDisplay,
    StatsTable,
  },
  data() {
    return {
      loading: false,
      loadingStats: false,
      bladedDatas: [],
      selectedData: [],
      statsData: [],
      
      // Chart Data
      chartType: 1,
      xValue: [],
      yValue: {},
      chartColor: "",
    };
  },
  mounted() {
    this.fetchDatas();
  },
  methods: {
    fetchDatas() {
      axios.get("/api/datas")
        .then((r) => {
          this.bladedDatas = r.data.bladeDatas;
        })
        .catch((e) => console.error(e));
    },
    getStatistics() {
      if (this.selectedData.length === 0) {
        this.$message.warning("请先选择变量");
        return;
      }
      this.loadingStats = true;
      axios.get("/api/value", {
        params: { nameArray: JSON.stringify(this.selectedData) }
      }).then((res) => {
        this.statsData = res.data.value.map((item) => ({
            ...item,
            min: parseFloat(item.min).toFixed(2),
            max: parseFloat(item.max).toFixed(2),
            average: parseFloat(item.average).toFixed(2),
            variance: parseFloat(item.virance || item.variance).toFixed(2), // 兼容后端拼写
            SDeviation: parseFloat(item.SDeviation).toFixed(2),
            RMSValue: parseFloat(item.RMSValue).toFixed(2),
        }));
      }).catch(e => console.error(e))
      .finally(() => {
        this.loadingStats = false;
      });
    },
    setChartType(type) {
      this.chartType = type;
      if (!this.chartColor) this.chartColor = "";
      this.fetchChartData(type);
    },
    fetchChartData(type) {
      if (this.selectedData.length === 0) return;
      
      this.loading = true;
      let url = "/api/timePlot";
      if (type === 2) url = "/api/spectrumPlot";
      if (type === 3) url = "/api/PSD";

      axios.get(url, {
        params: { name: this.selectedData } 
      }).then(res => {
        this.xValue = res.data.xValue;
        this.yValue = res.data.yValue;
      }).catch(e => console.error(e))
      .finally(() => {
        this.loading = false;
      });
    }
  }
};
</script>

<style scoped>
.home {
  width: 100%;
  height: 100vh;
  background: linear-gradient(180deg, rgba(6, 12, 33, 1) 0%, rgba(0, 26, 64, 1) 100%);
  color: white;
}
.main-col {
  height: 100%;
  display: flex;
  flex-direction: column;
}
.header-row {
  height: 10%;
  display: flex;
  justify-content: center;
  align-items: center;
}
.title-img {
  height: 80%;
}
.content-row {
  height: 90%;
  display: flex;
  padding: 10px;
}
.left-col {
  flex: 0.3;
  display: flex;
  flex-direction: column;
  padding-right: 10px;
}
.right-col {
  flex: 0.7;
  display: flex;
  flex-direction: column;
}
.control-bar {
  height: 40px;
  display: flex;
  align-items: center;
}
.logs-font {
  font-weight: bold;
  margin-right: 20px;
}
.btn {
  margin: 0 10px;
  cursor: pointer;
}
.btn:hover {
  color: #00d1ff;
}
.transparent-btn {
  background: transparent;
  border: none;
  color: white;
  font-size: 14px;
}
.color-picker {
  margin-left: 20px;
  border: none;
  height: 25px;
  cursor: pointer;
}
.underline-blue {
  width: 100%;
  height: 2px;
  background-color: rgba(0, 102, 255, 1);
  margin-bottom: 10px;
}
.chart-area {
  height: 45%;
  margin-bottom: 10px;
}
.progress-row {
  height: 30px;
  margin-bottom: 10px;
}
.stats-area {
  flex: 1;
  overflow: hidden;
}
</style>

