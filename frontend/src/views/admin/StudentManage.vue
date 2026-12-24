<template>
  <div class="manage-page">
    <div class="manage-header">
      <div class="manage-title">
        <h2>学生表</h2>
      </div>

      <div class="manage-toolbar">
        <!--复用的搜索框组件-->
        <!--suggestions是给子组件定义的Props属性名称-->
        <CommandSearch
          :suggestions="studentSearchOptions"
          @search="handleStudentSearch"
        />

        <el-button plain type="primary" :icon="Plus" @click="handleAddAccounts">
          新增数据
        </el-button>
        <el-button plain type="warning" :icon="Refresh" @click="handleReset">
          重置密码
        </el-button>
        <el-button plain type="danger" :icon="Delete" @click="handleDelete">
          删除账号
        </el-button>
      </div>
    </div>

    <AddAccountDialog
      :visible="dialogVisible"
      @dialog-closed="dialogVisible = false"
    />

    <el-table
      :data="studentList"
      class="manage-table"
      border
      stripe
      @selection-change="handleSelectionChange"
    >
      <el-table-column type="index" label="序号" width="80" align="center" />
      <el-table-column prop="user_id" label="用户ID" align="center" />
      <el-table-column prop="real_name" label="姓名" align="center" />
      <el-table-column prop="nickname" label="昵称" align="center" />
      <el-table-column prop="username" label="学号" align="center" />
      <el-table-column prop="class_name" label="班级" align="center" />
      <el-table-column type="selection" width="60" align="center" />
    </el-table>

    <div class="pagination-container">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        layout="prev, pager, next"
        :total="total"
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import {
  getStudentList,
  addStudentAccounts,
  deleteStudentAccount,
  resetStudentAccount,
} from "../../api/account_manage.js";
import { ref, onMounted } from "vue";
import { Delete, Plus, Refresh } from "@element-plus/icons-vue";
import { ElMessage, ElMessageBox } from "element-plus";
import CommandSearch from "../../components/CommandSearch.vue";
import AddAccountDialog from "../../components/AddAccountDialog.vue";

//获取学生列表
const studentList = ref([]);
const total = ref(0);
const currentPage = ref(1);
const pageSize = ref(20);
const getStudents = async () => {
  const res = await getStudentList(
    currentPage.value,
    pageSize.value,
    searchStudentCriteria.value,
    searchStudentKeyword.value,
  );
  studentList.value = res.data.data.list;
  total.value = res.data.data.total;
  console.log("获取到的学生账号为:", studentList.value);
};

//分页功能
const handlePageChange = (val) => {
  currentPage.value = val;
  getStudents();
};

//关联每一行的选择框
const selectedStudents = ref([]);
const handleSelectionChange = (val) => {
  selectedStudents.value = val;
  console.log(selectedStudents);
};

//准备一个所有搜索建议的数组，并与commandSearch绑定
const studentSearchOptions = [
  { value: "/user_id:" },
  { value: "/username:" },
  { value: "/real_name:" },
  { value: "/nickname:" },
  { value: "/class_name:" },
];

//接收子组件传来的数据,并进行查询
const searchStudentCriteria = ref("");
const searchStudentKeyword = ref("");
const handleStudentSearch = (data) => {
  searchStudentCriteria.value = data.searchCriteria;
  searchStudentKeyword.value = data.searchKeyword;
  currentPage.value = 1;
  getStudents();
};

const dialogVisible = ref(false);
//新增账号
const handleAddAccounts = () => {
  dialogVisible.value = true;
};

//删除选择的账号
const handleDelete = async () => {
  const selectedUsersId = selectedStudents.value.map((item) => item.user_id);
  if (selectedUsersId.length == 0) {
    ElMessage.warning("请选择要删除的学生账号！");
    return;
  }
  try {
    await ElMessageBox.confirm("确认要删除选中的账号吗？", "警告", {
      type: "warning",
      confirmButtonText: "确定",
      cancelButtonText: "取消",
    });
    const res = await deleteStudentAccount(selectedUsersId);
    if (res.data.code == 200) {
      ElMessage.success(res.data.msg);
    }
    getStudents();
  } catch (error) {
    if (error === "cancel" || error === "close") {
      console.log("用户取消了操作！");
      return;
    } else {
      ElMessage.error("系统异常，删除失败！");
      console.error(error);
    }
  }
};

//重置选择的账号
const handleReset = async () => {
  const selectedUsersId = selectedStudents.value.map((item) => item.user_id);
  if (selectedUsersId.length == 0) {
    ElMessage.warning("请选择要重置的学生账号！");
    return;
  }
  try {
    await ElMessageBox.confirm("确认要重置选中的账号吗？", "警告", {
      type: "warning",
      confirmButtonText: "确定",
      cancelButtonText: "取消",
    });
    const res = await resetStudentAccount(selectedUsersId);
    if (res.data.code == 200) {
      ElMessage.success(res.data.msg);
    }
    getStudents();
  } catch (error) {
    if (error === "cancel" || error === "close") {
      console.log("用户取消了操作！");
    } else {
      ElMessage.error("系统异常，重置失败！");
      console.error(error);
    }
  }
};

onMounted(() => {
  getStudents();
});
</script>

<style scoped>
.manage-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

/* 页面顶部 */
.manage-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

.manage-title {
  border-left: 5px solid #409eff;
  padding-left: 15px;
}

.manage-title h2 {
  margin: 0;
  font-size: 22px;
}

/* 操作工具栏 */
.manage-toolbar {
  display: flex;
  gap: 12px;
  align-items: center;
}

.manage-toolbar :deep(.el-button) {
  margin-left: 0;
}

/* 数据表格 */
.manage-table {
  width: 100%;
}

/* 分页 */
.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
