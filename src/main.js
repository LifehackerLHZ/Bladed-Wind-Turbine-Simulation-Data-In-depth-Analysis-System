import Vue from 'vue'
import App from './App.vue'
import axios from "axios";
import router from './router'
import '../src/style/global.css'; // 引入全局样式文件
import ElementUI from 'element-ui'; // 导入 Element UI
import 'element-ui/lib/theme-chalk/index.css'; // 导入 Element UI 的样式文件
import dataV from '@jiaminghi/data-view'
Vue.use(dataV)

Vue.config.productionTip = false
Vue.prototype.$axios = axios
Vue.use(ElementUI);
new Vue({
  router,
  render: h => h(App)
}).$mount('#app')
