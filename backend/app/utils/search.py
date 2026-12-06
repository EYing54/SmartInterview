# 导入需要的查表
from app.models.class_management import ClassManagement
from app.models.question import QuestionBank, TagPool
from app.models.user import User

# 添加类型注解
from sqlalchemy.orm import InstrumentedAttribute, Query

# 创建学生、教师和题库的搜索字段映射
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
def apply_condition_search(
    # 给形参添加类型注释，便于VSC识别
    base_query: Query,
    field_map: dict[str, tuple[InstrumentedAttribute, str]],
    search_criteria: str,
    search_keyword: str,
) -> Query:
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
    # 先对传入的参数做类型判断
    if not isinstance(search_criteria, str) or not isinstance(search_keyword, str):
        # python异常处理
        raise TypeError("搜索条件和关键词必须为字符串")
    search_criteria = search_criteria.strip()
    search_keyword = search_keyword.strip()
    # 参数判空
    # 都为空则返回袁术Query对象
    if not search_criteria and not search_keyword:
        return base_query
    # 其余情况的异常处理
    if not search_criteria or not search_keyword:
        raise ValueError("使用函数时必须同时提供搜索条件和关键词")
    if search_criteria not in field_map:
        raise ValueError("无匹配的搜索条件")
    # 从映射表里获取数据
    field, mode = field_map[search_criteria]
    # 不同搜索条件的处理
    if mode == "exact":
        try:
            keyword_id = int(search_keyword)
        except ValueError as e:
            raise ValueError("搜索关键词必须是整数") from e
        if keyword_id <= 0:
            raise ValueError("搜索关键词必须是正整数")
        base_query = base_query.filter(field == keyword_id)
        return base_query
    elif mode == "like":
        base_query = base_query.filter(field.contains(search_keyword, autoescape=True))
        return base_query
    else:
        raise ValueError("不支持的搜索模式")
