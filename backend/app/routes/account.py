from app.models.class_management import ClassManagement
from app.models.user import User

# isort:split
from app.utils.auth import role_required
from app.utils.create_account import create_account
from app.utils.encrypt import encrypt_password
from app.utils.search import (
    STUDENT_FIELD_MAP,
    TEACHER_FIELD_MAP,
    apply_condition_search,
)  # 导入公共搜索函数和字段映射表

# isort:split
from extensions import db
from flask import Blueprint, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

account_bp = Blueprint("account", __name__)


# 新增账号
@account_bp.route("/add_accounts", methods=["POST"])
@role_required(2)
def add_account():
    data = request.json or {}
    account_role = data.get("role")
    users = data.get("users")

    # 先对前端传来的数据做判空以及数据类型的校验
    # 判空
    if account_role is None or not users:
        return jsonify(
            {"code": 400, "msg": "请求失败，缺少必要参数！", "data": None}
        ), 400
    # 数据类型校验
    if type(account_role) is not int or account_role not in [0, 1]:
        return jsonify(
            {"code": 400, "msg": "创建账号的角色必须为整数0或1！", "data": None}
        ), 400
    if not isinstance(users, list):
        return jsonify(
            {"code": 400, "msg": "用户数据必须为列表类型！", "data": None}
        ), 400

    # 提取数据
    usernames = []
    validated_users = []
    for user in users:
        # 先判断前端传来的user对象是否是字典
        if not isinstance(user, dict):
            return jsonify(
                {"code": 400, "msg": "user对象必须为字典！", "data": None}
            ), 400
        # 提取数据后做校验
        username = user.get("username")
        real_name = user.get("real_name")
        if not isinstance(username, str) or not isinstance(real_name, str):
            return jsonify(
                {
                    "code": 400,
                    "msg": "账号的用户名和真实姓名必须为字符串！",
                    "data": None,
                }
            ), 400

        username = username.strip()
        real_name = real_name.strip()
        if not username or not real_name:
            return jsonify(
                {"code": 400, "msg": "账号的用户名和真实姓名不得为空！", "data": None}
            ), 400
        if len(username) > 20:
            return jsonify(
                {"code": 400, "msg": "用户名的长度不得超过20！", "data": None}
            ), 400
        if len(real_name) > 30:
            return jsonify(
                {"code": 400, "msg": "真实姓名的长度不得超过30", "data": None}
            ), 400
        usernames.append(username)
        validated_users.append({"username": username, "real_name": real_name})
    unique_usernames = set(usernames)
    if len(unique_usernames) != len(usernames):
        return jsonify(
            {"code": 400, "msg": "新增数据中存在重复用户名！", "data": None}
        ), 400

    # 查询数据库中是否有重复数据
    try:
        duplicated_users = User.query.filter(User.username.in_(usernames)).first()
        if duplicated_users:
            return jsonify(
                {"code": 409, "msg": "新增用户名与数据库中的数据重复！", "data": None}
            ), 409

        # 调用公共创建函数获得新的User对象并添加到数据库
        for user in validated_users:
            new_user = create_account(
                user.get("username"), user.get("real_name"), account_role
            )
            db.session.add(new_user)
        db.session.commit()
        return jsonify(
            {
                "code": 200,
                "msg": f"成功创建{len(validated_users)}个新账号！",
                "data": None,
            }
        )
    except (SQLAlchemyError, RuntimeError) as e:
        print(e)
        db.session.rollback()
        return jsonify({"code": 500, "msg": "账号创建失败！", "data": None}), 500


# 获取学生账号列表
@account_bp.route("/get_student_list", methods=["POST"])
@role_required(2)
def get_student_list():
    data = request.json or {}
    page = data.get("page", 1)
    size = data.get("size", 20)
    # 获取查询条件和关键词
    search_criteria = data.get("search_criteria", "")
    search_keyword = data.get("search_keyword", "")
    # 准备初始的Query对象
    student_base_query = (
        db.session.query(
            User.user_id,
            User.username,
            User.nickname,
            User.real_name,
            ClassManagement.class_name,
        )
        .filter(User.role == 0, User.is_deleted == 0)
        .outerjoin(ClassManagement, ClassManagement.class_id == User.class_id)
    )
    # 使用try&except获取函数产生的异常
    try:
        # 调用公共搜索函数
        student_query = apply_condition_search(
            student_base_query, STUDENT_FIELD_MAP, search_criteria, search_keyword
        )
    # 对从函数中捕获到的异常转为http响应并发送到前端
    except (ValueError, TypeError) as e:
        return jsonify({"code": 400, "msg": str(e), "data": None}), 400
    # 对数据进行分页处理
    pagination = student_query.paginate(page=page, per_page=size, error_out=False)
    # 从获取pagination对象中获取数据列表
    students = pagination.items
    result_list = []
    for i in students:
        i_dict = {
            "user_id": i.user_id,
            "username": i.username,
            "nickname": i.nickname,
            "real_name": i.real_name,
            "class_name": i.class_name or "暂无班级",
        }
        result_list.append(i_dict)
    return jsonify(
        {
            "code": 200,
            "msg": "学生查询成功！",
            "data": {"total": pagination.total, "list": result_list},
        }
    )


# 删除学生账号
@account_bp.route("/delete_s_account", methods=["POST"])
@role_required(2)
def delete_student():
    data = request.json or {}
    target_users_ids = data.get("user_ids")
    if not isinstance(target_users_ids, list):
        return jsonify(
            {"code": 400, "msg": "参数类型错误，必须是列表！", "data": None}
        ), 400
    if not target_users_ids:
        return jsonify(
            {"code": 400, "msg": "请求失败，缺少用户id！", "data": None}
        ), 400
    if not all(type(user_id) is int and user_id > 0 for user_id in target_users_ids):
        return jsonify({"code": 400, "msg": "用户ID必须是正整数！", "data": None}), 400
    target_users_ids = list(set(target_users_ids))
    # 限制当前接口只能删除学生账号
    update_count = User.query.filter(
        User.role == 0, User.is_deleted == 0, User.user_id.in_(target_users_ids)
    ).update({"is_deleted": 1}, synchronize_session=False)
    if update_count == 0:
        return jsonify({"code": 404, "msg": "账号不存在！"}), 404
    if update_count != len(target_users_ids):
        db.session.rollback()
        return jsonify(
            {"code": 404, "msg": "部分账号不存在或已删除！", "data": None}
        ), 404
    db.session.commit()
    return jsonify(
        {"code": 200, "msg": f"成功删除{update_count}个账号！", "data": None}
    )


# 重置学生账号的密码（默认密码：123456789）
@account_bp.route("/reset_s_account_password", methods=["POST"])
@role_required(2)
def reset_s_password():
    data = request.json or {}
    target_users_id = data.get("user_id")
    if not target_users_id or not isinstance(target_users_id, list):
        return jsonify({"code": 400, "msg": "未获取到有效的id！", "data": None}), 400
    default_password = encrypt_password("123456789")
    affected_rows = User.query.filter(User.user_id.in_(target_users_id)).update(
        {"password": default_password}
    )
    if affected_rows == 0:
        db.session.rollback()
        return jsonify({"code": 404, "msg": "未找到匹配的账号！"}), 404
    db.session.commit()
    return jsonify(
        {"code": 200, "msg": f"成功重置{affected_rows}个账号的密码", "data": None}
    )


# 获取教师账号列表
# 与获取学生账号列表的处理相同
@account_bp.route("/get_teacher_list", methods=["POST"])
@role_required(2)
def get_teacher_list():
    data = request.json or {}
    page = data.get("page", 1)
    size = data.get("size", 20)
    search_criteria = data.get("search_criteria", "")
    search_keyword = data.get("search_keyword", "")
    # 准备初始的Query对象
    teacher_base_query = db.session.query(
        User.user_id,
        User.username,
        User.nickname,
        User.real_name,
    ).filter(User.role == 1, User.is_deleted == 0)

    try:
        teacher_query = apply_condition_search(
            teacher_base_query, TEACHER_FIELD_MAP, search_criteria, search_keyword
        )
    except (ValueError, TypeError) as e:
        return jsonify({"code": 400, "msg": str(e), "data": None}), 400

    pagination = teacher_query.paginate(page=page, per_page=size, error_out=False)
    teachers = pagination.items
    result_list = []
    for i in teachers:
        i_dict = {
            "user_id": i.user_id,
            "username": i.username,
            "nickname": i.nickname,
            "real_name": i.real_name,
        }
        result_list.append(i_dict)
    return jsonify(
        {
            "code": 200,
            "msg": "教师查询成功！",
            "data": {"total": pagination.total, "list": result_list},
        }
    )


# 删除教师账号
@account_bp.route("/delete_t_account", methods=["POST"])
@role_required(2)
def delete_t_account():
    data = request.json or {}
    target_users_ids = data.get("user_ids")
    if not isinstance(target_users_ids, list):
        return jsonify(
            {"code": 400, "msg": "参数类型错误，必须是列表！", "data": None}
        ), 400
    if not target_users_ids:
        return jsonify(
            {"code": 400, "msg": "请求失败，缺少用户id！", "data": None}
        ), 400
    if not all(type(user_id) is int and user_id > 0 for user_id in target_users_ids):
        return jsonify({"code": 400, "msg": "用户ID必须是正整数！", "data": None}), 400
    target_users_ids = list(set(target_users_ids))
    # 限制当前接口只能删除教师账号
    update_count = User.query.filter(
        User.role == 1, User.is_deleted == 0, User.user_id.in_(target_users_ids)
    ).update({"is_deleted": 1}, synchronize_session=False)
    if update_count == 0:
        return jsonify({"code": 404, "msg": "账号不存在！"}), 404
    if update_count != len(target_users_ids):
        db.session.rollback()
        return jsonify(
            {"code": 404, "msg": "部分账号不存在或已删除！", "data": None}
        ), 404
    db.session.commit()
    return jsonify(
        {"code": 200, "msg": f"成功删除{update_count}个账号！", "data": None}
    )


# 重置教师账号的密码（默认密码：123456789）
@account_bp.route("/reset_t_account_password", methods=["POST"])
@role_required(2)
def reset_t_password():
    data = request.json or {}
    target_users_id = data.get("user_id")
    if not target_users_id or not isinstance(target_users_id, list):
        return jsonify({"code": 400, "msg": "未获取到有效的id！", "data": None}), 400
    default_password = encrypt_password("123456789")
    affected_rows = User.query.filter(User.user_id.in_(target_users_id)).update(
        {"password": default_password}
    )
    if affected_rows == 0:
        db.session.rollback()
        return jsonify({"code": 404, "msg": "未找到匹配的账号！"}), 404
    db.session.commit()
    return jsonify(
        {"code": 200, "msg": f"成功重置{affected_rows}个账号的密码", "data": None}
    )
