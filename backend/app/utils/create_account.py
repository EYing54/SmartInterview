import datetime

from app.models.user import User
from app.utils.encrypt import encrypt_password


def create_account(username: str, real_name: str, role: int) -> User:
    """
    根据已校验的用户数据创建User对象。

    默认使用用户名作为昵称，对初始密码进行哈希处理，
    并初始化头像路径、创建时间及逻辑删除状态。
    函数仅负责构建用户对象。

    Args:
        username (str): 用户名
        real_name (str): 真实姓名
        role (int): 用户角色，0为学生，1为教师

    Returns:
        User: 初始化完成且尚未加入数据库会话的用户对象。

    Raises:
        RuntimeError: 密码哈希所需的密钥未配置。
    """
    hashed_password = encrypt_password("123456")
    new_user = User(
        username=username,
        nickname=username,
        password=hashed_password,
        role=role,
        real_name=real_name,
        avatar_path="",
        create_time=datetime.datetime.now(),
        is_deleted=0,
    )
    return new_user
