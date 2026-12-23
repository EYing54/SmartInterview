<template>
  <el-dialog
    :model-value="props.visible"
    title="新增数据"
    @close="emit('dialogClosed')"
    @closed="backToSelect"
  >
    <div v-if="currentView === 'select'">
      <div>
        <el-button @click="manualAdd">手动增加</el-button>
      </div>
      <div>
        <el-button @click="batchAdd">批量增加</el-button>
      </div>
    </div>

    <div v-else-if="currentView === 'manual'">
      <div>
        <el-button :icon="Back" text @click="backToSelect" />
      </div>

      <div>
        <el-table :data="newUsers">
          <el-table-column prop="username" label="用户名" align="center">
            <template #default="scope">
              <el-input v-model="scope.row.username" />
            </template>
          </el-table-column>
          <el-table-column prop="real_name" label="真实姓名" align="center">
            <template #default="scope">
              <el-input v-model="scope.row.real_name" />
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div>
        <el-button :icon="Plus" text @click="addNewRow" />
      </div>
    </div>

    <div v-else-if="currentView === 'batch'">
      <div>
        <el-button :icon="Back" text @click="backToSelect" />
      </div>
    </div>
  </el-dialog>
</template>

<script setup>
import { ref } from "vue";
import { Back, Plus } from "@element-plus/icons-vue";

// 用于控制弹窗当前显示内容的变量
const currentView = ref("select");
// 用于添加新的用户对象
const newUsers = ref([{ username: "", real_name: "" }]);

// 定义visible属性
const props = defineProps({ visible: Boolean });
// 定义emit
const emit = defineEmits(["dialogClosed"]);

// 控制当前的弹窗的显示内容
const manualAdd = () => {
  currentView.value = "manual";
};
const batchAdd = () => {
  currentView.value = "batch";
};
const backToSelect = () => {
  currentView.value = "select";
  newUsers.value = [{ username: "", real_name: "" }];
};

const addNewRow = () => {};
</script>
