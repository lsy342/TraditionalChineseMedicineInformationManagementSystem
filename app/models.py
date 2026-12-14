import json
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from flask_login import UserMixin

mail = Mail()

# 初始化数据库
db = SQLAlchemy()


# 用户模型
class User(db.Model, UserMixin):
    __tablename__ = 'user'

    email = db.Column(db.String(100), primary_key=True, nullable=False)  # 邮箱
    username = db.Column(db.String(150), unique=True, nullable=False)  # 用户名
    password = db.Column(db.String(255), nullable=False)  # 密码
    is_admin = db.Column(db.Boolean, default=False)  # 是否为管理员

    def get_id(self):
        # 返回 email 作为唯一标识
        return self.email

# 验证码模型
class Captcha(db.Model):
    __tablename__ = 'captcha'

    email = db.Column(db.String(100), primary_key=True, nullable=False)  # 邮箱
    captcha = db.Column(db.String(100), nullable=False)

# 中药材模型
class Medicine(db.Model):
    __tablename__ = 'medicine'

    编号 = db.Column(db.Integer, primary_key=True)  # 主键，自增
    名称 = db.Column(db.String(255), nullable=False, unique=True)  # 药材名称
    英文 = db.Column(db.String(255), nullable=True)  # 英文名称
    别名 = db.Column(db.String(255), nullable=True)  # 别名
    功效 = db.Column(db.Text, nullable=True)  # 功效
    经脉 = db.Column(db.String(255), nullable=True)  # 经脉
    主治 = db.Column(db.Text, nullable=True)  # 主治
    用法用量 = db.Column(db.Text, nullable=True)  # 用法用量
    注意禁忌 = db.Column(db.Text, nullable=True)  # 注意禁忌
    性味 = db.Column(db.Text, nullable=True)
    归经 = db.Column(db.Text, nullable=True)

    @classmethod
    def get_medicines(cls):
        # 使用 ORM 查询，仅选择 编号 和 名称 字段
        return cls.query.with_entities(cls.编号, cls.名称).all()

    @classmethod
    def search_medicine(cls, keyword):
        """模糊查询药材名称或别名"""
        return cls.query.filter(
            (cls.名称.ilike(f"%{keyword}%")) | (cls.别名.ilike(f"%{keyword}%"))
        ).all()


    def to_dict(self):
        dict = {
            '编号': self.编号,
            '名称': self.名称,
            '英文': self.英文,
            '别名': self.别名,
            '功效': self.功效,
            '经脉': self.经脉,
            '主治': self.主治,
            '用法用量': self.用法用量,
            '注意禁忌': self.注意禁忌,
            '性味': self.性味,
            '归经': self.归经,
        }
        return dict

class Prescription(db.Model):
    __tablename__ = 'prescription'

    编号 = db.Column(db.Integer, primary_key=True, autoincrement=True)  # 主键，自增
    名称 = db.Column(db.String(255), nullable=False)
    出处 = db.Column(db.String(255), nullable=True)
    组成 = db.Column(db.String(255), nullable=True)
    主治 = db.Column(db.String(255), nullable=True)
    用法 = db.Column(db.String(255), nullable=True)

    @classmethod
    def get_prescriptions_by_medicine(cls, medicine_name):
        """根据药材名称获取包含该药材的验方"""
        return cls.query.filter(cls.组成.ilike(f"%{medicine_name}%")).all()

class Disease(db.Model):
    __tablename__ = 'disease'

    编号 = db.Column(db.Integer, primary_key=True, autoincrement=True)
    名称 = db.Column(db.String(255), nullable=False)
    主要症状 = db.Column(db.String(255), nullable=True)
    中医证型 = db.Column(db.String(255), nullable=True)
    推荐验方 = db.Column(db.String(255), nullable=True)
    推荐药材 = db.Column(db.String(255), nullable=True)
    用药禁忌 = db.Column(db.String(255), nullable=True)

    @classmethod
    def get_disease_by_name(cls, name):
        """根据疾病名称获取疾病信息"""
        return cls.query.filter_by(名称=name).first()

class MedicineFavorite(db.Model):
    __tablename__ = 'medicine_favorites'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), nullable=False)
    medicine_id = db.Column(db.Integer, nullable=False)

class PrescriptionFavorite(db.Model):
    __tablename__ = 'prescription_favorites'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), nullable=False)
    prescription_id = db.Column(db.Integer, nullable=False)

class DiseaseFavorite(db.Model):
    __tablename__ = 'disease_favorites'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), nullable=False)
    disease_id = db.Column(db.Integer, nullable=False)

class History(db.Model):
    __tablename__ = 'history'
    id = db.Column(db.Integer, primary_key=True)
    user_email = db.Column(db.String(100), nullable=False)
    item_type = db.Column(db.Enum('medicine', 'prescription', 'disease'), nullable=False)
    item_id = db.Column(db.String(50), nullable=False)
    item_name = db.Column(db.String(255), nullable=False)
    visit_time = db.Column(db.DateTime, default=datetime.utcnow)

class ViewCount(db.Model):
    __tablename__ = 'view_counts'
    id = db.Column(db.Integer, primary_key=True)
    item_type = db.Column(db.Enum('medicine', 'prescription', 'disease'), nullable=False)
    item_id = db.Column(db.Integer, nullable=False)
    view_count = db.Column(db.Integer, default=0)

    __table_args__ = (
        db.UniqueConstraint('item_type', 'item_id', name='unique_item_view'),
    )

class QA(db.Model):
    __tablename__ = 'qa'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), nullable=False)
    item_type = db.Column(db.Enum('medicine', 'prescription', 'disease'), nullable=False)
    item_id = db.Column(db.Integer, nullable=False)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    answered_at = db.Column(db.DateTime)
