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
          <el-table-column>
            <template #default="scope">
              <el-button :icon="Delete" text @click="deleteRow(scope.$index)" />
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div>
        <el-button :icon="Plus" text @click="addNewRow" />
      </div>

      <div>
        <el-alert
          v-if="errorMessage.length > 0"
          title="操作失败"
          type="error"
          show-icon
          :closable="false"
        >
          <span
            v-for="message in errorMessage"
            :key="message"
            style="display: block"
          >
            {{ message }}
          </span>
        </el-alert>
      </div>
      <div>
        <el-button plain type="primary" @click="handleConfirm">确认</el-button>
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
import { Back, Delete, Plus } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";

// 用于控制弹窗当前显示内容的变量
const currentView = ref("select");
// 用于添加新的用户对象
const newUsers = ref([{ username: "", real_name: "" }]);

// 定义visible属性
const props = defineProps({ visible: Boolean });
// 定义emit事件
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
  errorMessage.value = [];
};
const addNewRow = () => {
  newUsers.value.push({ username: "", real_name: "" });
};
const deleteRow = (index) => {
  newUsers.value.splice(index, 1);
};

//存放错误提示信息的数组
const errorMessage = ref([]);
const handleConfirm = () => {
  //初始化errorMessage，清除旧的errorMessage
  errorMessage.value = [];
  if (newUsers.value.length == 0) {
    ElMessage.warning("(⋋▂⋌) 不可以提供空数组");
    console.log("newUsers数组不能为空！");
    return;
  }

  //使用字典记录出错的行，方便对用户的提示
  const validationErrors = {
    emptyRows: [],
    invalidUsernameRows: [],
    invalidRealNameRows: [],
    repeatUsernameRows: {},
  };
  for (const [index, user] of newUsers.value.entries()) {
    const username = user.username.trim();
    const realName = user.real_name.trim();
    if (!username || !realName) {
      validationErrors.emptyRows.push(index + 1);
    }
    if (username.length > 20) {
      validationErrors.invalidUsernameRows.push(index + 1);
    }
    if (realName.length > 30) {
      validationErrors.invalidRealNameRows.push(index + 1);
    }
    //若username为空则结束当前循环，不记录空的username
    if (!username) {
      continue;
    }
    //判断是否有username重复的行，并用字典进行记录
    //当repeatUsernameRows字典中存在当前的键，就对该键的值push当前的行数
    //当repeatUsernameRows字典中不存在当前的键，则新增键值对做记录
    if (Object.hasOwn(validationErrors.repeatUsernameRows, username)) {
      validationErrors.repeatUsernameRows[username].push(index + 1);
    } else {
      validationErrors.repeatUsernameRows[username] = [index + 1];
    }
  }

  if (validationErrors.emptyRows.length > 0) {
    errorMessage.value.push(
      `(°ロ°) 第${validationErrors.emptyRows.join("、")}行有空的用户信息`,
    );
  }
  if (validationErrors.invalidUsernameRows.length > 0) {
    errorMessage.value.push(
      `(⊙_⊙) 第${validationErrors.invalidUsernameRows.join("、")}行的用户名长度超过20个字符了`,
    );
  }
  if (validationErrors.invalidRealNameRows.length > 0) {
    errorMessage.value.push(
      `(¬_¬) 第${validationErrors.invalidRealNameRows.join("、")}行的真实姓名长度超过30个字符了`,
    );
  }

  for (const rows of Object.values(validationErrors.repeatUsernameRows)) {
    if (rows.length > 1) {
      errorMessage.value.push(`(/- -)/ 第${rows.join("、")}行的用户名重复`);
    }
  }
};
</script>
