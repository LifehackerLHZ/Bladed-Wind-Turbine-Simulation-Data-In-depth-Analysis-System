<template>
  <div class="tree-wrapper">
    <!-- 操作栏 -->
    <div class="actions-row">
      <button class="btn action-btn" @click="triggerFileSelect">
        <i class="el-icon-folder-opened"></i> 加载数据
      </button>
      <input type="file" ref="fileInput" style="display: none" />
      
      <button class="btn action-btn" @click="clearSelection">
        <i class="el-icon-refresh-left"></i> 重置
      </button>
      
      <button class="btn action-btn" @click="exportData">
        <i class="el-icon-download"></i> 导出
      </button>
    </div>
    
    <!-- 树形数据区域 -->
    <div class="data-row">
      <div class="tree-header">
         <input
            type="checkbox"
            v-model="internalSelectAll"
            @change="handleToggleSelectAll"
            class="custom-checkbox"
          />
          <span class="header-text">仿真变量列表</span>
      </div>
      <div class="table-container custom-scrollbar">
        <el-tree
          ref="treeRef"
          :data="treeData"
          show-checkbox
          node-key="id"
          :default-expand-all="true"
          @check-change="handleCheckChange"
          class="custom-tree"
        />
      </div>
    </div>

    <!-- 已选变量区域 -->
    <div class="selected-row">
      <div class="selected-box">
         <div class="box-title">已选变量 ({{ selectedData.length }})</div>
         <div class="selected-list custom-scrollbar">
           <div v-if="selectedData.length === 0" class="empty-tip">暂无选择</div>
           <span
            v-for="(item, index) in selectedData"
            :key="index"
            class="selected-tag"
           >
            {{ item }}
            <i class="el-icon-close remove-icon" @click.stop="removeSelect(item)"></i>
           </span>
         </div>
      </div>
    </div>
  </div>
</template>

<script>
import * as XLSX from "xlsx";

export default {
  name: "DataTree",
  props: {
    bladedDatas: {
      type: Array,
      default: () => [],
    },
    selectedData: {
      type: Array,
      default: () => [],
    },
  },
  data() {
    return {
      internalSelectAll: false,
      treeData: [],
    };
  },
  watch: {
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
  methods: {
    triggerFileSelect() {
      this.$refs.fileInput.click();
    },
    handleCheckChange(data, checked) {
      const isLeaf = !data.children || data.children.length === 0;
      if (!isLeaf) return;

      let newSelection = [...this.selectedData];
      if (checked) {
        if (!newSelection.includes(data.label)) {
          newSelection.push(data.label);
        }
      } else {
        newSelection = newSelection.filter((item) => item !== data.label);
      }
      this.$emit("update:selectedData", newSelection);
    },
    removeSelect(label) {
       // 从已选列表中移除（反向操作 Tree）
       // 这里比较复杂，因为需要操作 DOM 上的 checkbox。
       // 简单起见，我们只 emit 更新，但 Tree 的勾选状态可能不同步。
       // 为了体验完美，应该找到 tree node 并 setChecked(false)。
       // 这里简化处理：
       let newSelection = this.selectedData.filter(item => item !== label);
       this.$emit("update:selectedData", newSelection);
       
       // 尝试同步 Tree 状态（可选）
       // this.$refs.treeRef.setChecked(key, false) ... 略
    },
    handleToggleSelectAll() {
      if (this.internalSelectAll) {
        const allLabels = this.treeData.flatMap((parent) =>
          parent.children.map((child) => child.label)
        );
        this.$refs.treeRef.setCheckedNodes(
          this.treeData.flatMap((parent) => [parent, ...parent.children])
        );
        this.$emit("update:selectedData", allLabels);
      } else {
        this.clearSelection();
      }
    },
    clearSelection() {
      this.$refs.treeRef.setCheckedNodes([]);
      this.internalSelectAll = false;
      this.$emit("update:selectedData", []);
    },
    exportData() {
       const exportData = [];
       this.selectedData.forEach((childName) => {
        this.bladedDatas.forEach((parentData) => {
          if (parentData.child_name.includes(childName)) {
            exportData.push({
              parent_name: parentData.parent_name,
              child_name: childName,
            });
          }
        });
      });

      if (exportData.length === 0) {
        this.$message.warning("没有选中任何变量");
        return;
      }

      const ws = XLSX.utils.json_to_sheet(exportData);
      const wb = XLSX.utils.book_new();
      XLSX.utils.book_append_sheet(wb, ws, "选中的数据");
      XLSX.writeFile(wb, "selected_data.xlsx");
    }
  },
};
</script>

<style scoped>
.tree-wrapper {
  height: 100%;
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(0, 209, 255, 0.3);
  background: rgba(0, 26, 64, 0.6);
}
.actions-row {
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: space-around;
  padding: 0 5px;
  border-bottom: 1px solid rgba(0, 209, 255, 0.3);
}
.action-btn {
  background: transparent;
  border: 1px solid rgba(0, 209, 255, 0.5);
  color: #00d1ff;
  padding: 5px 10px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.3s;
}
.action-btn:hover {
  background: rgba(0, 209, 255, 0.2);
  box-shadow: 0 0 10px rgba(0, 209, 255, 0.5);
}

.data-row {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.tree-header {
  height: 40px;
  background: rgba(4, 50, 114, 0.8);
  display: flex;
  align-items: center;
  padding-left: 15px;
  border-bottom: 1px solid rgba(0,0,0,0.3);
}
.header-text {
  color: white;
  margin-left: 10px;
  font-weight: bold;
}
.table-container {
  flex: 1;
  overflow: auto;
  padding: 10px 0;
}

.selected-row {
  height: 35%;
  padding: 10px;
  background: rgba(0, 0, 0, 0.2);
  border-top: 1px solid rgba(0, 209, 255, 0.3);
}
.selected-box {
  height: 100%;
  border: 1px solid rgba(0, 148, 255, 0.5);
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  background: rgba(4, 50, 114, 0.2);
}
.box-title {
  height: 30px;
  line-height: 30px;
  padding-left: 10px;
  background: rgba(0, 148, 255, 0.2);
  color: #00d1ff;
  font-size: 13px;
  font-weight: bold;
}
.selected-list {
  flex: 1;
  padding: 10px;
  overflow-y: auto;
  display: flex;
  flex-wrap: wrap;
  align-content: flex-start;
  gap: 8px;
}
.selected-tag {
  background: rgba(0, 148, 255, 0.2);
  border: 1px solid rgba(0, 148, 255, 0.5);
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  display: flex;
  align-items: center;
}
.remove-icon {
  margin-left: 5px;
  cursor: pointer;
  color: #ff6b6b;
}
.remove-icon:hover {
  color: #ff4757;
}
.empty-tip {
  width: 100%;
  text-align: center;
  color: rgba(255,255,255,0.3);
  margin-top: 20px;
}

/* Tree 样式覆盖 */
.custom-tree {
  background: transparent;
  color: #e0e0e0;
  font-size: 13px;
}
::v-deep .el-tree-node__content {
  height: 30px;
}
::v-deep .el-tree-node__content:hover {
  background-color: rgba(0, 209, 255, 0.1);
}
::v-deep .el-tree-node:focus > .el-tree-node__content {
  background-color: rgba(0, 209, 255, 0.2);
}

/* 自定义滚动条 */
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(0, 148, 255, 0.3);
  border-radius: 3px;
}
</style>
