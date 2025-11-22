<template>
  <div class="line">
    <div class="com-line" ref="line_ref"></div>
    <div class="line-footer"></div>
  </div>
</template>

<script>
export default {
  name: "xs-line",
  data() {
    return {
      chartInstance: null,
    };
  },
  mounted() {
    this.initChart();
    this.getData();
  },
  methods: {
    initChart() {
      this.chartInstance = this.$echarts.init(this.$refs.line_ref);
    },
    async getData() {
      await this.updateChart();
    },
    updateChart() {
      let myColor = ["#1089E7", "#F57474", "#56D0E3", "#f8b448", "#8B78F6"];
      const options = {
        title: {
          text: "电能质量",
          x: "center",
          y: "top",
          textAlign: "center",
          textStyle: {
            color: "#fff",
          },
        },

        grid: {
          top: "10%",
          left: "30%",
          right: "15%",
          bottom: "10%",
          // containLabel: true
        },
        // 不显示x轴的相关信息
        xAxis: {
          show: false,
        },
        yAxis: [
          {
            type: "category",
            inverse: true,
            // data: ["95分以上", "90-95分", "80-90分", "60-80分", "60分以下"],
            data: ["150ms", "50ms", "60ms", "30ms", "10ms"],
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: {
              color: "#fff",
            },
          },
          {
            data: ["150ms", "50ms", "60ms", "30ms", "10ms"],
            inverse: true,
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: {
              color: "#fff",
            },
          },
        ],

        series: [
          {
            name: "条",
            type: "bar",
            data: [150, 50, 60, 30, 10],
            yAxisIndex: 0,
            itemStyle: {
              barBorderRadius: 20,
              color: function (params) {
                return myColor[params.dataIndex];
              },
            },
            barCategoryGap: 50,
            barWidth: 10,
            label: {
              show: true,
              position: "inside",
              formatter: "{c}ms",
            },
          },
          {
            name: "框",
            type: "bar",
            barCategoryGap: 50,
            barWidth: 15,
            yAxisIndex: 1,
            data: [150, 150, 150, 150, 150],
            itemStyle: {
              color: "none",
              borderColor: "#00c1de",
              borderWidth: 3,
              barBorderRadius: 15,
            },
          },
        ],
      };

      this.chartInstance.setOption(options);
    },
  },
};
</script>

<style>
.line {
  width: 100%;
  height: 300px;
  overflow: hidden;
  position: relative;
  padding: 5px;
  margin: 10px;
  text-align: center;
}

.com-line {
  padding: 10px;
  background: url(../static/images/line.png) rgba(255, 255, 255, 0.03);
  background-size: cover;
  border: 1px solid rgba(25, 186, 139, 0.17);
  width: 95%;
  height: 300px;
  overflow: hidden;
}

.line::before {
  position: absolute;
  top: 0;
  left: 0;
  width: 10px;
  height: 10px;
  border-left: 2px solid #02a6b5;
  border-top: 2px solid #02a6b5;
  content: "";
}

.line::after {
  position: absolute;
  top: 0;
  right: 0;
  width: 10px;
  height: 10px;
  border-right: 2px solid #02a6b5;
  border-top: 2px solid #02a6b5;
  content: "";
}

.line-footer {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
}

.line-footer::before {
  position: absolute;
  bottom: 0;
  right: 0;
  width: 10px;
  height: 10px;
  border-right: 2px solid #02a6b5;
  border-bottom: 2px solid #02a6b5;
  content: "";
}

.line-footer::after {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 10px;
  height: 10px;
  border-left: 2px solid #02a6b5;
  border-bottom: 2px solid #02a6b5;
  content: "";
}
</style>