<template>
	<div class="home">
		<transition-loading :isShow="loadShow" />

		<div class="chart-list">
			<home-header />
			<div style="padding: 0 8px" class="chart-content">
				<!-- 整体布局 左 中 右 -->
				<a-row :gutter="[8, 8]" class="chart-content-row">
					<!-- 左侧 -->
					<a-col v-bind="leftRightCol" class="chart-content-col">
						<a-row class="chart-content-left">
							<a-col class="chart-content-left-item" :span="24">
								<ModuleItem title="风速与风能利用率" :loading="initLoading" style="cursor: pointer">
									<div :ref="reviewEfficient.container" class="chart-container" />
								</ModuleItem>
							</a-col>
							<a-col class="chart-content-left-item" :span="24">
								<ModuleItem title="风机转速" :loading="initLoading" style="cursor: pointer">
									<div :ref="openRankChart.container" class="chart-container"></div>
								</ModuleItem>
							</a-col>
						</a-row>
					</a-col>
					<!-- 中间 -->
					<a-col v-bind="centerCol" class="chart-content-col">
						<a-row class="chart-content-center">
							<a-col class="chart-content-center-item" :span="24">
								<ModuleItem :loading="initLoading" title="世界地图">
									<div
										ref="chinaMapRef"
										class="chart-container"
										style="height: 1000px; width: 110%; padding-bottom: 20px"
									/>
									<span style="color:white;position:absolute;top:375px;left:20px;">GS京(2022)1061</span>
								</ModuleItem>
							</a-col>
							<a-col class="chart-content-center-item" :span="24">
								<ModuleItem title="具体仿真数据" :loading="github.loading" style="cursor: pointer">
									<div class="virtual-list-content">
										<list-header :titleList="titleList" />
										<new-virtual-list
											:data-source="github.dataSource"
											:loading="github.loading"
											@scroll-end="github.addData"
											class="virtual-list"
										>
											<template #item="{ item }">
												<a-tooltip placement="top" color="rgba(73, 146, 255, 0.8)">
													<template #title>
														<span>项目名：{{ item.name }}</span>
													</template>
													<div class="virtual-list-item" @click="radarFirst.chart.addRadarData(item.name)">
														<span class="virtual-list-item-col">{{ item.name }}</span>
														<span class="virtual-list-item-col">{{ item.influence }}</span>
														<span class="virtual-list-item-col">{{ item.trend }}</span>
														<span class="virtual-list-item-col">{{ item.response }}</span>
														<span class="virtual-list-item-col">{{ item.activity }}</span>
														<span class="virtual-list-item-col">{{ item.github }}</span>
														<span class="virtual-list-item-col">{{ item.score }}</span>
													</div>
												</a-tooltip>
											</template>
										</new-virtual-list>
									</div>
								</ModuleItem>
							</a-col>
						</a-row>
					</a-col>
					<!-- 右侧 -->
					<a-col v-bind="leftRightCol" class="chart-content-col">
						<a-row class="chart-content-right">
							<a-col class="chart-content-right-item" :span="24">
								<ModuleItem title="发电功率" :loading="initLoading" style="cursor: pointer" @click="handlePowerClick">
									<div :ref="attentChart.container" class="chart-container"></div>
								</ModuleItem>
							</a-col>
							<a-col class="chart-content-right-item" :span="24">
								<ModuleItem title="功率谱图" :loading="initLoading" style="cursor: pointer">
									<div :ref="deverChart.container" class="chart-container"></div>
								</ModuleItem>
							</a-col>
							<a-col class="chart-content-right-item" :span="24">
								<ModuleItem title="解析报告" :loading="initLoading" style="width: 100%; padding: 20px; cursor: pointer">
									<div class="table-container">
										<table class="checkbox-table">
											<thead>
												<tr>
													<th>状态</th>
													<th>内容</th>
												</tr>
											</thead>
											<tbody>
												<tr v-for="(item, index) in items" :key="index" :style="getRowStyle(index)">
													<td>
														<input type="checkbox" v-model="item.selected" class="checkbox-input" />
													</td>
													<td>{{ item.content }}</td>
												</tr>
											</tbody>
										</table>
									</div>
								</ModuleItem>
							</a-col>
						</a-row>
					</a-col>
				</a-row>
				<!-- 背景地球 -->
				<earth-bg />
			</div>
		</div>
	</div>
	<!-- 弹窗 -->
	<chart-modal
		v-model:visible="chartModalData.visible"
		:type="chartModalData.type"
		:defaultValue="chartModalData.selectValue"
	/>
</template>

<script setup lang="ts">
import * as echarts from 'echarts';
// import chinaMap from '@/assets/json/china.json';

// echarts.registerMap('china', chinaMap);
import worldMap from '@/assets/json/world.json';

echarts.registerMap('world', worldMap); // 注册世界地图

import { nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue';
import { debounce } from 'lodash';

import indexImg from '@/assets/images/index-bg.png';
import centerImg from '@/assets/images/center.png';
import headerImg from '@/assets/images/home-header.png';
import mapImg from '@/assets/images/map.png';
import lbxImg from '@/assets/images/lbx.png';
import jtImg from '@/assets/images/jt.png';

import HomeHeader from './components/home-header/index.vue';
import EarthBg from './components/earth-bg/index.vue';
import ChartModal from './components/chart-modal/index.vue';
import ListHeader from './components/list-header/index.vue';
import IndexNum from './components/index-num/index.vue';
import RadarList from './components/radar-list/index.vue';

import useOpenRank from './composables/use-open-rank';
import useOpenRank2 from './composables/use-open-rank2';
import useOpenRank3 from './composables/use-open-rank3';
import useReviewEfficient from './composables/use-review-efficient';
import useChartModal from './composables/use-chart-modal';
import useGithub from './composables/use-github';
import useRadar from './composables/use-radar';

import useOptionStore from '@/store/option';
import useInitData from '@/store/initData';

import { titleList, leftRightCol, centerCol } from './config';

import { getInit, getOptions } from './service';
const items = ref([
	{ content: '具体数据分析', selected: false },
	{ content: '气象数据', selected: false },
	{ content: '风机运行状态', selected: false },
	{ content: '发电性能', selected: false },
	{ content: '风险分析', selected: false },
	{ content: '风电场数据', selected: false }
]);

// 获取行的背景颜色样式
const getRowStyle = index => {
	return index % 2 === 0
		? { backgroundColor: '#032D62', color: 'white' }
		: { backgroundColor: '#043046', color: 'white' };
};
const chartModalData = useChartModal();
const openRankChart = useOpenRank({ showHandler: chartModalData.changeVisible, type: 2 });
const deverChart = useOpenRank3({ showHandler: chartModalData.changeVisible, type: 3 });
const attentChart = useOpenRank2({ showHandler: chartModalData.changeVisible, type: 4 });
const projectChart = useOpenRank({ showHandler: chartModalData.changeVisible, type: 5 });
const reviewEfficient = useReviewEfficient(chartModalData.changeVisible);
const github = useGithub();
const radarFirst = useRadar();

const optionStore = useOptionStore();
const initDataStore = useInitData();
const chinaMapRef = ref<HTMLElement | null>(null); // 地图 DOM 容器引用
// 地图！！
onMounted(() => {
	const chart = echarts.init(chinaMapRef.value);

	const locations = [
		{ name: '中国', country: 'China', lat: 35.8617, lon: 104.1954 },
		{ name: '美国', country: 'USA', lat: 37.0902, lon: -95.7129 },
		{ name: '加拿大', country: 'Canada', lat: 56.1304, lon: -106.3468 },
		{ name: '俄罗斯', country: 'Russia', lat: 61.524, lon: 105.3188 },
		{ name: '英国', country: 'United Kingdom', lat: 55.3781, lon: -3.436 },
		{ name: '法国', country: 'France', lat: 46.6034, lon: 1.8883 },
		{ name: '德国', country: 'Germany', lat: 51.1657, lon: 10.4515 },
		{ name: '澳大利亚', country: 'Australia', lat: -25.2744, lon: 133.7751 },
		{ name: '印度', country: 'India', lat: 20.5937, lon: 78.9629 },
		{ name: '巴西', country: 'Brazil', lat: -14.235, lon: -51.9253 },
		{ name: '南非', country: 'South Africa', lat: -30.5595, lon: 22.9375 },
		{ name: '埃及', country: 'Egypt', lat: 26.8206, lon: 30.8025 },
		{ name: '日本', country: 'Japan', lat: 36.2048, lon: 138.2529 },
		{ name: '韩国', country: 'South Korea', lat: 35.9078, lon: 127.7669 },
		{ name: '阿根廷', country: 'Argentina', lat: -38.4161, lon: -63.6167 },
		{ name: '墨西哥', country: 'Mexico', lat: 23.6345, lon: -102.5528 },
		{ name: '印度尼西亚', country: 'Indonesia', lat: -0.7893, lon: 113.9213 },
		{ name: '沙特阿拉伯', country: 'Saudi Arabia', lat: 23.8859, lon: 45.0792 },
		{ name: '土耳其', country: 'Turkey', lat: 38.9637, lon: 35.2433 },
		{ name: '意大利', country: 'Italy', lat: 41.8719, lon: 12.5674 }
	];

	// 添加模拟数据
	locations.forEach(loc => {
		loc.weather = '晴';
		loc.elevation = Math.floor(Math.random() * 3000) + 'm';
		loc.wind = (Math.random() * 10).toFixed(1) + ' m/s';
		loc.contact = `${loc.country.toLowerCase().replace(/ /g, '')}@example.com`;
	});

	const data = locations.map(loc => ({
		name: loc.country,
		value: [loc.lon, loc.lat],
		...loc
	}));

	chart.setOption({
		geo: {
			map: 'world',
			roam: true,
			label: { show: false },
			itemStyle: {
				areaColor: '#0a54ea',
				borderColor: '#fff'
			}
		},
		tooltip: {
			trigger: 'item',
			formatter: function (params) {
				const d = params.data;
				return `
          <b>${d.country}</b><br/>
          经纬度：${d.lat}, ${d.lon}<br/>
          天气：${d.weather}<br/>
          海拔：${d.elevation}<br/>
          风速：${d.wind}<br/>
          联系人：${d.contact}
        `;
			}
		},
		series: [
			{
				name: '世界标记点',
				type: 'scatter',
				coordinateSystem: 'geo',
				data: data,
				symbolSize: 10,
				itemStyle: {
					color: '#ffcc00'
				}
			}
		]
	});
});

/**
 * @description 处理全部图表的缩放
 */
const chartResize = debounce(() => {
	openRankChart.chart.resizeChart();
	reviewEfficient.chart.resizeChart();
	radarFirst.chart.resizeChart();
	deverChart.chart.resizeChart();
	attentChart.chart.resizeChart();
	projectChart.chart.resizeChart();
}, 500);

const loadShow = ref<boolean>(true);
const imgCount = 6;
let curCount = 0;
const addImgCount = () => {
	curCount++;
	if (curCount === imgCount) {
		loadShow.value = false;
	}
};

const loadImg = () => {
	const imgArr = [indexImg, centerImg, headerImg, mapImg, lbxImg, jtImg];
	imgArr.forEach(item => {
		const newImage = new Image();
		newImage.src = item;
		newImage.onload = () => {
			addImgCount();
		};
	});
};

const getOptionsData = async () => {
	const res = await getOptions();
	if (res.code === 200) {
		optionStore.option = res.data || [];
	}
};

const initData = reactive({
	openRank: 0,
	gitHub: 0
});

const initLoading = ref<boolean>(false);
function handlePowerClick() {
	window.location.href = 'http://localhost:5177/';
}

const getInitData = async () => {
	initLoading.value = true;
	const res = await getInit();
	const fakeList = [
		{
			name: '测试项目A',
			openrank: {
				50: 2,
				100: 5,
				150: 9,
				200: 12,
				250: 15,
				300: 18,
				350: 20
			},
			developer_activity: {
				50: 12,
				100: 7,
				150: 14,
				200: 5,
				250: 19,
				300: 2,
				350: 11
			},
			project_attention: {
				50: 2000,
				100: 2200,
				150: 2400,
				200: 2600,
				250: 2700,
				300: 2900,
				350: 3000
			},
			project_activity: {
				50: 2,
				100: 3,
				150: 8,
				200: 11,
				250: 16,
				300: 19,
				350: 21
			}
		},
		{
			name: '测试项目B',
			openrank: {
				50: 1,
				100: 4,
				150: 7,
				200: 9,
				250: 11,
				300: 15,
				350: 17
			},
			developer_activity: {
				50: 4,
				100: 9,
				150: 1,
				200: 17,
				250: 6,
				300: 15,
				350: 13
			},
			project_attention: {
				50: 1200,
				100: 1400,
				150: 1600,
				200: 1800,
				250: 2000,
				300: 2200,
				350: 2400
			},
			project_activity: {
				50: 1,
				100: 2,
				150: 4,
				200: 6,
				250: 9,
				300: 12,
				350: 14
			}
		},
		{
			name: '测试项目C',
			openrank: {
				50: 5,
				100: 9,
				150: 12,
				200: 15,
				250: 18,
				300: 14,
				350: 10
			},
			developer_activity: {
				50: 8,
				100: 17,
				150: 3,
				200: 12,
				250: 10,
				300: 5,
				350: 18
			},
			project_attention: {
				50: 2100,
				100: 2300,
				150: 2500,
				200: 2700,
				250: 2800,
				300: 2950,
				350: 2990
			},
			project_activity: {
				50: 4,
				100: 8,
				150: 10,
				200: 14,
				250: 17,
				300: 11,
				350: 7
			}
		}
	];

	if (res.code === 200) {
		nextTick(() => {
			initDataStore.list = res.data.list || [];
			openRankChart.chart.initChart(fakeList, 'openrank');
			deverChart.chart.initChart(fakeList, 'developer_activity');
			attentChart.chart.initChart(fakeList, 'project_attention');
			projectChart.chart.initChart(fakeList, 'project_activity');
			reviewEfficient.chart.initChart(res.data.list);
			radarFirst.chart.initChart(res.data.list);
		});
		initData.openRank = res.data.other.openrankAverage;
		initData.gitHub = res.data.other.githubAverage;
	}
	initLoading.value = false;
};

onMounted(() => {
	loadImg();
	getOptionsData();
	getInitData();
	github.addData();
	window.addEventListener('resize', chartResize);
});

onBeforeUnmount(() => {
	window.removeEventListener('resize', chartResize);
});
</script>

<style lang="scss" scoped>
.home {
	position: relative;
	width: 100%;
	height: 100%;
	background: url('@/assets/images/index-bg.png') no-repeat;
	background-size: 100% 100%;

	.chart-list {
		height: 100%;

		.chart-content {
			height: calc(100% - 77px);
			margin-top: 12px;

			.chart-content-row,
			.chart-content-col {
				height: 100%;
			}

			.chart-container {
				width: 100%;
				height: 100%;
			}
			.virtual-list-content {
				display: flex;
				flex-direction: column;
				height: 98%;
				padding: 0 8px;

				.virtual-list-item {
					display: flex;
					gap: 8px;
					align-items: center;
					padding: 4px;
					color: rgb(255 255 255);
					cursor: pointer;

					&:hover {
						color: #68d8ff;
						background: rgb(255 255 255 / 10%);
					}

					&-col {
						width: 16%;
						overflow: hidden;
						text-align: center;
						text-overflow: ellipsis;
						white-space: nowrap;
					}

					&-col:nth-child(1) {
						width: 19.5%;
						text-align: left;
					}
				}
			}

			&-left {
				flex-direction: column;
				row-gap: 8px !important;
				height: 100%;

				&-item:nth-child(1) {
					flex: 2;
				}

				&-item:nth-child(2) {
					flex: 1;
				}
			}

			&-center {
				flex-direction: column;
				row-gap: 8px !important;
				height: 100%;

				&-item:nth-child(1) {
					flex: 2;

					.index-data {
						display: flex;
						flex-direction: column;
						height: 100%;
						margin: 0 16px;
					}
				}

				&-item:nth-child(2) {
					flex: 1;
				}
			}

			&-right {
				flex-direction: column;
				row-gap: 8px !important;
				height: 100%;

				&-item {
					flex: 1;
				}
			}
		}
	}
}

// 小屏幕下的样式
@media (max-width: 576px) {
	.home {
		height: unset;
		background: #060c20;

		.chart-content {
			.chart-content-col:first-child {
				height: 1000px !important;
			}

			&-left,
			&-center {
				&-item {
					flex: 1 !important;
				}
			}

			.chart-content-col:nth-child(2) {
				height: 1500px !important;
			}

			.chart-content-col:nth-child(3) {
				height: 1500px !important;
			}
		}
	}
}
</style>

<style lang="scss">
.ant-tooltip-inner {
	min-height: unset;
}

.tooltip-review {
	// width: 80%;
	overflow: hidden;

	.tooltip-title {
		width: 180px;
		overflow: hidden;
		text-overflow: ellipsis;
	}

	.tooltip-btn {
		width: max-content;
		padding: 2px 5px;
		margin: 5px 5px 0 0;
		color: #ffffff;
		cursor: pointer;
		background-color: #ff6e76;
		border-radius: 4px;
	}

	.tooltip-item {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
	}

	.tooltip-label-icon {
		display: flex;
		align-items: center;
		margin-right: 5px;
		overflow: hidden;

		.tooltip-label {
			overflow: hidden;
			text-overflow: ellipsis;
		}

		.tooltip-icon {
			width: 6px;
			height: 6px;
			margin-right: 5px;
			border-radius: 50%;
		}
	}

	.tooltip-value {
		flex: 1;
		flex-shrink: 0;
		font-size: 15px;
		font-weight: bold;
		color: #666666;
	}
}

.table-container {
	width: 100%;
	overflow-y: auto; /* 添加垂直滚动条 */
	//   max-height: 400px; /* 限制表格最大高度 */
	display: flex;
	align-items: center;
	justify-content: center;
	overflow: auto;
	border-radius: 15px;
}

.checkbox-table {
	width: 100%;
	border-collapse: collapse;
}

.checkbox-table th,
.checkbox-table td {
	padding: 10px;
	text-align: left;
	font-size: 14px;
	color: white;
}

.checkbox-table th {
	background-color: #032d62;
}

.checkbox-table tr:nth-child(odd) {
	background-color: #043046;
}

.checkbox-table tr:nth-child(even) {
	background-color: #032d62;
}

.checkbox-table input[type='checkbox'] {
	margin: 0;
	cursor: pointer; /* 鼠标悬停时变成手形 */
}

.checkbox-table input[type='checkbox']:hover {
	cursor: pointer; /* 确保在复选框上方悬停时显示手形 */
}
</style>
