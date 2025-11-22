<template>
  <div class="chart-container">
    <div id="chart" style="width: 100%; height: 100%"></div>
  </div>
</template>

<script>
import * as echarts from "echarts";

export default {
  name: "ChartDisplay",
  props: {
    xValue: {
      type: Array,
      default: () => [],
    },
    yValue: {
      type: Object,
      default: () => ({}),
    },
    chartType: {
      type: Number,
      default: 1, // 1=时序图, 2=频谱, 3=功率谱
    },
    chartColor: {
      type: String,
      default: "",
    },
  },
  data() {
    return {
      chartInstance: null,
      defaultColors: {
        1: "#ff5733",
        2: "#3498db",
        3: "#2ecc71",
      },
    };
  },
  watch: {
    chartType() {
      this.drawChart();
    },
    xValue() {
      this.drawChart();
    },
    yValue: {
      handler() {
        this.drawChart();
      },
      deep: true,
    },
    chartColor() {
      this.drawChart();
    },
  },
  mounted() {
    this.initChart();
    window.addEventListener("resize", this.handleResize);
  },
  beforeDestroy() {
    window.removeEventListener("resize", this.handleResize);
    if (this.chartInstance) {
      this.chartInstance.dispose();
    }
  },
  methods: {
    initChart() {
      this.chartInstance = echarts.init(document.getElementById("chart"));
      this.drawChart();
    },
    handleResize() {
      if (this.chartInstance) {
        this.chartInstance.resize();
      }
    },
    drawChart() {
      if (!this.chartInstance) return;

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
          axisLine: { lineStyle: { color: "#fff" } },
          axisLabel: {
            color: "#fff",
            formatter: "{value} s",
          },
        },
        yAxis: {
          type: "value",
          name:
            this.chartType === 2 ? "dB" : this.chartType === 3 ? "dB/Hz" : "",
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

      this.chartInstance.setOption(option, true); // true for not merging to clear old series
    },
  },
};
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 100%;
}
</style>



