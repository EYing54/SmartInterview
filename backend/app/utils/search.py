# 导入需要的查表
from app.models.class_management import ClassManagement
from app.models.question import QuestionBank, TagPool
from app.models.user import User

# 创建学生、教师、题目三张映射表
STUDENT_FIELD_MAP = {
    "/user_id:": (User.user_id, "exact"),
    "/username:": (User.username, "like"),
    "/real_name:": (User.real_name, "like"),
    "/nickname:": (User.nickname, "like"),
    "/class_name:": (ClassManagement.class_name, "like"),
}
TEACHER_FIELD_MAP = {
    "/user_id:": (User.user_id, "exact"),
    "/username:": (User.username, "like"),
    "/real_name:": (User.real_name, "like"),
    "/nickname:": (User.nickname, "like"),
}
QUESTION_FIELD_MAP = {
    "/question_id:": (QuestionBank.question_id, "exact"),
    "/question:": (QuestionBank.question, "like"),
    "/answer:": (QuestionBank.answer, "like"),
    "/tag_name:": (TagPool.tag_name, "like"),
}


# 创建公共的查询函数
def apply_condition_search(base_query, field_map, search_criteria, search_keyword):
    """
    根据搜索条件和关键词，对初始查询对象追加筛选条件。

    Args:
        base_query: 初始Query对象。
        field_map: 字段映射字典。
        search_criteria: 搜索条件。
        search_keyword: 搜索关键词。

    Returns:
        追加搜索条件后的新的Query对象。
    """
    if not isinstance(search_criteria, str) or not isinstance(search_keyword, str):
        pass
