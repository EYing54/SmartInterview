import request from "../utils/request";

export const getStudentList = (
  page,
  size,
  searchCriteria = "",
  searchKeyword = "",
) => {
  return request.post("/get_student_list", {
    page: page,
    size: size,
    search_criteria: searchCriteria,
    search_keyword: searchKeyword,
  });
};

export const getTeacherList = (
  page,
  size,
  searchCriteria = "",
  searchKeyword = "",
) => {
  return request.post("/get_teacher_list", {
    page: page,
    size: size,
    search_criteria: searchCriteria,
    search_keyword: searchKeyword,
  });
};

export const addStudentAccounts = (users) => {
  return request.post("/add_accounts", {
    role: 0,
    users: users,
  });
};

export const addTeacherAccounts = (users) => {
  return request.post("/add_accounts", {
    role: 1,
    users: users,
  });
};

export const deleteStudentAccount = (userIds) => {
  return request.post("/delete_s_account", { user_ids: userIds });
}; //user_id的数据类型是数组

export const deleteTeacherAccount = (userIds) => {
  return request.post("/delete_t_account", { user_ids: userIds });
};

export const resetStudentAccount = (userIds) => {
  return request.post("/reset_s_account_password", { user_id: userIds });
}; //user_id的数据类型也是数组

export const resetTeacherAccount = (userIds) => {
  return request.post("/reset_t_account_password", { user_id: userIds });
};
