import json

import wtforms
from flask import current_app
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo

from app.models import User, Captcha

class RegisterForm(FlaskForm):
    email = StringField('邮箱', validators=[DataRequired(message="请输入邮箱！"), Email(message="邮箱格式错误！")])
    captcha = StringField('验证码', validators=[DataRequired(message="验证码不能为空")])
    username = StringField('用户名', validators=[DataRequired(message="请输入用户名！")])
    password = PasswordField('密码', validators=[DataRequired(message="请输入密码！"),
                                                 Length(min=6, max=20, message="密码长度必须在6到20个字符之间")])
    confirm_password = PasswordField('确认密码', validators=[DataRequired(message="请确认密码！"),
                                                             EqualTo('password', message="两次密码输入不一致!")])
    register_submit = SubmitField('立即注册')

    def validate_email(self, field):
        email = field.data
        user = User.query.filter_by(email=email).first()
        if user:
            raise wtforms.ValidationError(message="该邮箱已被注册！")


    def validate_captcha(self, field):
        captcha = field.data
        email = self.email.data  # 获取表单中填写的邮箱
        r = current_app.redis
        key = f"email:{email}"
        rightCaptcha = r.get(key)
        if not rightCaptcha:
            raise wtforms.ValidationError(message="验证码无效！")
        if captcha != rightCaptcha:
            raise wtforms.ValidationError(message="验证码与邮箱不匹配！")
        r.delete(key)




    # def validate_captcha(self, field):
    #     captcha = field.data
    #     email = self.email.data  # 获取表单中填写的邮箱
    #     # 验证验证码是否与邮箱绑定且有效
    #     captcha_entry = Captcha.query.filter_by(email=email, captcha=captcha).first()
    #     if not captcha_entry:
    #         raise wtforms.ValidationError(message="验证码无效或与邮箱不匹配！")

class LoginForm(FlaskForm):
    email = StringField('邮箱', validators=[DataRequired(message="请输入邮箱！"), Email(message="邮箱格式错误！")])
    password = PasswordField('密码', validators=[DataRequired(message="请输入密码！")])
    login_submit = SubmitField('登录')

    def validate_email(self, field):
        email = field.data
        user = User.query.filter_by(email=email).first()
        if not user:
            raise wtforms.ValidationError(message="该用户不存在！")

    def validate_password(self, field):
        password = field.data
        email = self.email.data
        password_entry = User.query.filter_by(email=email, password=password).first()
        if not password_entry:
            raise wtforms.ValidationError(message="密码错误！")