<template>
  <div class="stats-container">
    <div class="title-row">
      <span class="title-font">统计值分析</span>
    </div>
    <div class="table-wrapper">
      <table class="custom-table">
        <thead>
          <tr>
            <th>变量名</th>
            <th>最小值</th>
            <th>最大值</th>
            <th>均值</th>
            <th>方差</th>
            <th>标准差</th>
            <th>均方根 (RMS)</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(item, index) in data"
            :key="index"
            :class="{
              'row-even': index % 2 === 0,
              'row-odd': index % 2 !== 0,
            }"
          >
            <td class="var-name" :title="item.name">{{ item.name }}</td>
            <td>{{ formatVal(item.min) }}</td>
            <td>{{ formatVal(item.max) }}</td>
            <td>{{ formatVal(item.average) }}</td>
            <td>{{ formatVal(item.variance) }}</td>
            <td>{{ formatVal(item.SDeviation) }}</td>
            <td>{{ formatVal(item.RMSValue) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
export default {
  name: "StatsTable",
  props: {
    data: {
      type: Array,
      default: () => [],
    },
  },
  methods: {
    formatVal(val) {
      if (val === 'NaN' || val === undefined || val === null) return '-';
      return val;
    }
  }
};
</script>

<style scoped>
.stats-container {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 10px;
  box-sizing: border-box;
}
.title-row {
  height: 35px;
  display: flex;
  align-items: center;
  margin-bottom: 5px;
  border-left: 4px solid #00d1ff; /* 增加左侧装饰条 */
  padding-left: 10px;
  background: linear-gradient(90deg, rgba(0, 209, 255, 0.1) 0%, rgba(0,0,0,0) 100%);
}
.title-font {
  color: #00d1ff;
  font-weight: bold;
  font-size: 16px;
  letter-spacing: 1px;
}
.table-wrapper {
  flex: 1;
  overflow: auto;
  position: relative;
  border: 1px solid rgba(0, 102, 255, 0.3);
  border-radius: 4px;
}
.custom-table {
  width: 100%;
  border-collapse: collapse;
  color: white;
  table-layout: fixed;
}
.custom-table thead {
  position: sticky;
  top: 0;
  background-color: rgba(0, 50, 100, 0.9); /* 更深的表头背景 */
  z-index: 2;
  box-shadow: 0 2px 4px rgba(0,0,0,0.3);
}
.custom-table th {
  padding: 12px 8px;
  color: #00d1ff; /* 表头文字改为亮蓝色 */
  font-weight: 500;
  font-size: 14px;
  text-align: center;
}
.custom-table td {
  text-align: center;
  padding: 10px 8px;
  font-size: 13px;
  border-bottom: 1px solid rgba(255,255,255,0.05);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.var-name {
  text-align: left !important;
  padding-left: 15px !important;
  color: #e0e0e0;
}
.row-odd {
  background-color: rgba(3, 45, 98, 0.4);
}
.row-even {
  background-color: rgba(4, 48, 70, 0.4);
}
.row-odd:hover, .row-even:hover {
  background-color: rgba(0, 209, 255, 0.2); /* 悬停高亮 */
  cursor: default;
}
/* 滚动条样式 */
.table-wrapper::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
.table-wrapper::-webkit-scrollbar-track {
  background: rgba(0,0,0,0.2);
}
.table-wrapper::-webkit-scrollbar-thumb {
  background-color: rgba(0, 148, 255, 0.5);
  border-radius: 3px;
}
.table-wrapper::-webkit-scrollbar-thumb:hover {
  background-color: rgba(0, 148, 255, 0.8);
}
</style>
