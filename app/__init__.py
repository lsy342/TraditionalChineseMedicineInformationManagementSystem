from flask import Flask
from flask_mail import Mail
from flask_login import LoginManager
from app.models import db, User
from app.routes.public_routes import public_routes
from app.routes.admin_routes import admin_routes
import redis


def create_app():
    app = Flask(__name__)
    app.secret_key = "abcd"
    login_manager = LoginManager(app)

    # 定义未登录用户访问受保护页面时的跳转路由
    login_manager.login_view = 'public.login'
    login_manager.login_message = "请先登录后访问该页面！"
    login_manager.login_message_category = "warning"

    # 加载用户的回调函数
    @login_manager.user_loader
    def load_user(email):
        return User.query.filter_by(email=email).first()

    # 配置数据库
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost/chinese_medicine?charset=utf8mb4'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'fa13e2988bfbf5e11712b6ab8c91d21cbd261864'
    db.init_app(app)

    # 配置邮箱
    app.config['MAIL_SERVER'] = 'smtp.qq.com'  # 服务提供商
    app.config['MAIL_PORT'] = 465
    app.config['MAIL_USE_SSL'] = True
    app.config['MAIL_USE_TLS'] = False
    app.config['MAIL_USERNAME'] = '2856130661@qq.com'  # 邮箱账号
    app.config['MAIL_PASSWORD'] = 'obszvrrlcfvcdheg'  # 邮箱密码或授权码
    app.config['MAIL_DEFAULT_SENDER'] = ('2856130661@qq.com')  # 默认发件人
    mail = Mail(app)
    mail.init_app(app)

    r = redis.Redis(
        host='localhost',
        port=6379,
        db=0,
        decode_responses=True
    )
    app.redis = r

    # 注册蓝图
    app.register_blueprint(public_routes)
    app.register_blueprint(admin_routes)

    return app
