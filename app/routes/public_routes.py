import json
import random
import string

from flask import Blueprint, render_template, request, url_for, flash, redirect, jsonify, current_app
from flask_mail import Message
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import tuple_

from app.data_preprocessing import *
from app.forms import RegisterForm, LoginForm
from app.models import Medicine, Prescription, Captcha, mail, db, User, Disease, MedicineFavorite, DiseaseFavorite, \
    PrescriptionFavorite, History, ViewCount, QA

# 创建 Blueprint
public_routes = Blueprint('public', __name__)


@public_routes.route('/')
def index():
    recommended_items = []
    if current_user.is_authenticated:
        email = current_user.email
        # 浏览记录和收藏记录
        history = History.query.filter_by(user_email=email).all()
        viewed = {(h.item_type, h.item_id) for h in history}

        fav_meds = db.session.query(MedicineFavorite.medicine_id).filter_by(email=email).all()
        fav_pres = db.session.query(PrescriptionFavorite.prescription_id).filter_by(email=email).all()
        fav_dis = db.session.query(DiseaseFavorite.disease_id).filter_by(email=email).all()

        favorites = {
                        ('medicine', m[0]) for m in fav_meds
                    } | {
                        ('prescription', p[0]) for p in fav_pres
                    } | {
                        ('disease', d[0]) for d in fav_dis
                    }

        # 用户相关的项（浏览或收藏过） → 按浏览量排序
        related_ids = list(viewed | favorites)
        if related_ids:
            related_views = (
                db.session.query(ViewCount)
                .filter(
                    tuple_(ViewCount.item_type, ViewCount.item_id).in_(related_ids)
                )
                .order_by(ViewCount.view_count.desc())
                .limit(7)  # 先推荐7个
                .all()
            )
            recommended_items.extend(related_views)

        # 再补充热门项（用户没看过也没收藏过）
        exclude_ids = set((v.item_type, v.item_id) for v in recommended_items) | viewed
        remaining = 10 - len(recommended_items)

        if remaining > 0:
            others = (
                db.session.query(ViewCount)
                .filter(~tuple_(ViewCount.item_type, ViewCount.item_id).in_(exclude_ids))
                .order_by(ViewCount.view_count.desc())
                .limit(remaining)
                .all()
            )
            recommended_items.extend(others)

    else:
        # 未登录用户推荐总热度前10
        recommended_items = (
            db.session.query(ViewCount)
            .order_by(ViewCount.view_count.desc())
            .limit(10)
            .all()
        )

        # 获取具体对象数据
    final_recommendations = []
    for rec in recommended_items:
        if rec.item_type == 'medicine':
            item = Medicine.query.get(rec.item_id)
        elif rec.item_type == 'prescription':
            item = Prescription.query.get(rec.item_id)
        elif rec.item_type == 'disease':
            item = Disease.query.get(rec.item_id)
        else:
            continue

        if item:
            final_recommendations.append({
                'type': rec.item_type,
                'id': rec.item_id,
                'name': item.名称,
            })

    medicine_count = Medicine.query.count()
    prescription_count = Prescription.query.count()
    disease_count = Disease.query.count()
    return render_template(
        "index.html",
        active_page='index',
        medicine_count=medicine_count,
        prescription_count=prescription_count,
        disease_count=disease_count,
        recommendations=final_recommendations
    )


@public_routes.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():  # 表单验证通过
        # 创建新用户
        new_user = User(
            email=form.email.data,
            username=form.username.data,
            password=form.password.data
        )
        db.session.add(new_user)
        db.session.commit()
        flash("注册成功！", "success")
        return redirect(url_for('public.login'))
    return render_template("register.html", form=form)


@public_routes.route('/captcha/email')
def get_captcha():
    # /captcha/email?email=xxx@xx.com
    email = request.args.get('email')
    if not email:
        return jsonify({"message": "邮箱不能为空"}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"message": "邮箱已注册"}), 409

    r = current_app.redis
    key = f"email:{email}"
    captcha = ''.join(random.choices(string.digits, k=4))
    r.set(key, captcha, ex=300)

    # 发送验证码邮件
    message = Message(subject="中医药信息管理系统", recipients=[email], body=f"您的验证码是：{captcha}")
    mail.send(message)

    return jsonify({"message": "Captcha sent successfully"}), 200



# @public_routes.route('/captcha/email')
# def get_captcha():
#     # /captcha/email?email=xxx@xx.com
#     email = request.args.get('email')
#     if not email:
#         return jsonify({"message": "邮箱不能为空"}), 400
#
#     # 检查邮箱是否已注册
#     existing_user = User.query.filter_by(email=email).first()
#     if existing_user:
#         return jsonify({"message": "邮箱已注册"}), 409
#
#     try:
#         # 删除旧验证码
#         Captcha.query.filter_by(email=email).delete()
#         db.session.commit()
#
#         # 生成新的验证码
#         captcha = ''.join(random.choices(string.digits, k=4))
#
#         # 保存到数据库
#         email_captcha = Captcha(email=email, captcha=captcha)
#         db.session.add(email_captcha)
#         db.session.commit()
#
#         # 发送验证码邮件
#         message = Message(subject="中医药信息管理系统", recipients=[email], body=f"您的验证码是：{captcha}")
#         mail.send(message)
#
#         return jsonify({"message": "Captcha sent successfully"}), 200
#     except Exception as e:
#         db.session.rollback()  # 回滚数据库操作
#         print(f"Error sending captcha: {e}")
#         return jsonify({"message": "验证码发送失败，请稍后再试"}), 500


@public_routes.route('/validate_email', methods=['GET'])
def validate_email():
    email = request.args.get('email')
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({'success': False, 'message': '邮箱已注册'})
    return jsonify({'success': True, 'message': '邮箱可用'})


@public_routes.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data).first()
        login_user(existing_user)
        return redirect(url_for('public.index'))
    return render_template("login.html", form=form)


@public_routes.route('/logout')
@login_required  # 必须登录后才能访问
def logout():
    logout_user()
    flash("您已成功登出！", "info")
    return redirect(url_for('public.login'))


@public_routes.route('/search/keyword')
def search():
    keywords = request.args.get('keyword', '').strip()  # 获取关键字，支持多个关键词
    category = request.args.get('category', 'all')  # 搜索类别
    page = int(request.args.get('page', 1))  # 当前页码
    per_page = 20  # 每页数量

    if not keywords:
        return {"message": "请输入搜索关键字！"}, 400

    try:
        # 将多个关键词拆分为列表（支持空格或逗号分隔）
        keyword_list = [kw.strip() for kw in keywords.replace(',', ' ').split() if kw.strip()]
        if not keyword_list:
            return {"message": "请输入有效的搜索关键字！"}, 400

        # 全类别搜索
        if category == 'all':
            # 查询疾病表
            disease_query = Disease.query.filter(
                db.or_(
                    *[db.or_(Disease.名称.ilike(f"%{kw}%"), Disease.主要症状.ilike(f"%{kw}%")) for kw in keyword_list]
                )
            ).distinct()
            disease_results = [{"id": d.编号, "name": d.名称, "type": "disease"} for d in disease_query.all()]

            # 查询中药材表
            medicine_query = Medicine.query.filter(
                db.or_(
                    *[db.or_(Medicine.名称.ilike(f"%{kw}%"), Medicine.别名.ilike(f"%{kw}%")) for kw in keyword_list]
                )
            ).distinct()
            medicine_results = [{"id": m.编号, "name": m.名称, "type": "medicine"} for m in medicine_query.all()]

            # 查询推荐方剂表
            prescription_query = Prescription.query.filter(
                db.or_(*[Prescription.名称.like(f"%{kw}%") for kw in keyword_list])
            )
            prescription_results = [{"id": p.编号, "name": p.名称, "type": "prescription"} for p in
                                    prescription_query.all()]

            # 合并结果
            all_results = disease_results + medicine_results + prescription_results
            category_label = "全部"

        # 中药材搜索
        elif category == 'medicine':
            medicine_query = Medicine.query.filter(
                db.or_(*[Medicine.名称.like(f"%{kw}%") for kw in keyword_list])
            )
            all_results = [{"id": m.编号, "name": m.名称, "type": "medicine"} for m in medicine_query.all()]
            category_label = "中药材"

        # 经典验方搜索
        elif category == 'prescription':
            prescription_query = Prescription.query.filter(
                db.or_(*[Prescription.名称.like(f"%{kw}%") for kw in keyword_list])
            )
            all_results = [{"id": p.编号, "name": p.名称, "type": "prescription"} for p in prescription_query.all()]
            category_label = "经典验方"

        # 常见疾病搜索
        else:  # 默认疾病搜索
            disease_query = Disease.query.filter(
                db.or_(*[Disease.名称.like(f"%{kw}%") for kw in keyword_list])
            )
            all_results = [{"id": d.编号, "name": d.名称, "type": "disease"} for d in disease_query.all()]
            category_label = "常见疾病"

        # 排序（按名称升序）
        all_results.sort(key=lambda x: x["name"])

        # 分页
        start = (page - 1) * per_page
        end = start + per_page
        paginated_results = all_results[start:end]

        # 计算总页数
        total_pages = (len(all_results) + per_page - 1) // per_page

        # 渲染模板
        return render_template(
            'search.html',
            category=category_label,
            keyword=keywords,
            results=paginated_results,
            page=page,
            total_pages=total_pages,
            current_user=current_user,
        )

    except Exception as e:
        return {"message": f"搜索失败: {str(e)}"}, 500


@public_routes.route('/history')
def history():
    page = request.args.get('page', 1, type=int)  # 获取当前页码，默认为第 1 页
    per_page = 20  # 每页显示的数量

    # 查询数据库，分页获取信息
    history_query = History.query.filter_by(user_email=current_user.email).order_by(History.visit_time.desc())
    history = history_query.paginate(page=page, per_page=per_page, error_out=False)  # Pagination 对象

    # 计算总页数
    total_pages = history.pages

    return render_template(
        'history.html',
        history=history.items,  # 包含元组的列表
        page=page,
        total_pages=total_pages,
        current_user=current_user
    )


@public_routes.route('/favorites')
@login_required
def favorites():
    email = current_user.email
    medicine_ids = db.session.query(MedicineFavorite.medicine_id).filter_by(email=email).all()
    prescription_ids = db.session.query(PrescriptionFavorite.prescription_id).filter_by(email=email).all()
    disease_ids = db.session.query(DiseaseFavorite.disease_id).filter_by(email=email).all()

    medicine_ids = [mid[0] for mid in medicine_ids]
    prescription_ids = [pid[0] for pid in prescription_ids]
    disease_ids = [did[0] for did in disease_ids]

    medicines = Medicine.query.filter(Medicine.编号.in_(medicine_ids)).all()
    prescriptions = Prescription.query.filter(Prescription.编号.in_(prescription_ids)).all()
    diseases = Disease.query.filter(Disease.编号.in_(disease_ids)).all()

    return render_template('favorites.html',
                           medicines=medicines,
                           prescriptions=prescriptions,
                           diseases=diseases)


@public_routes.route('/add_favorite', methods=['POST'])
@login_required
def add_favorite():
    data = request.json
    item_type = data.get('type')
    item_id = data.get('id')
    email = current_user.email

    if item_type == 'medicine':
        new_fav = MedicineFavorite(email=email, medicine_id=item_id)
        db.session.add(new_fav)
        try:
            db.session.commit()
            return jsonify({'success': True})
        except:
            db.session.rollback()
            return jsonify({'success': False, 'message': '已收藏或错误'}), 400
    elif item_type == 'prescription':
        new_fav = PrescriptionFavorite(email=email, prescription_id=item_id)
        db.session.add(new_fav)
        try:
            db.session.commit()
            return jsonify({'success': True})
        except:
            db.session.rollback()
            return jsonify({'success': False, 'message': '已收藏或错误'}), 400
    else:
        new_fav = DiseaseFavorite(email=email, disease_id=item_id)
        db.session.add(new_fav)
        try:
            db.session.commit()
            return jsonify({'success': True})
        except:
            db.session.rollback()
            return jsonify({'success': False, 'message': '已收藏或错误'}), 400

    return jsonify({'success': False, 'message': '类型无效'}), 400


@public_routes.route('/remove_favorite', methods=['POST'])
@login_required
def remove_favorite():
    data = request.json
    item_type = data.get('type')
    item_id = data.get('id')
    email = current_user.email

    try:
        if item_type == 'medicine':
            MedicineFavorite.query.filter_by(email=email, medicine_id=item_id).delete()
        elif item_type == 'prescription':
            PrescriptionFavorite.query.filter_by(email=email, prescription_id=item_id).delete()
        elif item_type == 'disease':
            DiseaseFavorite.query.filter_by(email=email, disease_id=item_id).delete()
        else:
            return jsonify({'success': False, 'message': '类型错误'}), 400

        db.session.commit()
        return jsonify({'success': True})
    except:
        db.session.rollback()
        return jsonify({'success': False, 'message': '取消收藏失败'}), 500


@public_routes.route('/ask_question', methods=['POST'])
@login_required
def ask_question():
    item_type = request.form.get('item_type')
    item_id = request.form.get('item_id')
    question = request.form.get('question', '').strip()

    if not question:
        return jsonify({'success': False, 'message': '问题不能为空'})
    qa = QA(
        email=current_user.email,
        item_type=item_type,
        item_id=item_id,
        question=question
    )
    db.session.add(qa)
    db.session.commit()
    return jsonify({'success': True, 'message': '问题提交成功'})


@public_routes.route('/medicine')
def medicine():
    page = request.args.get('page', 1, type=int)  # 获取当前页码，默认为第 1 页
    per_page = 20  # 每页显示的药材数量

    # 查询数据库，分页获取药材信息
    medicines_query = Medicine.query.with_entities(Medicine.编号, Medicine.名称)
    medicines = medicines_query.paginate(page=page, per_page=per_page, error_out=False)  # Pagination 对象

    # 计算总页数
    total_pages = medicines.pages

    return render_template(
        'medicine.html',
        medicines=medicines.items,  # 包含元组的列表
        page=page,
        total_pages=total_pages,
        active_page='medicine',
        current_user=current_user
    )


@public_routes.route('/medicine/<string:medicine_name>')
def medicine_detail(medicine_name):
    r = current_app.redis
    redis_key = f'medicine:{medicine_name}'
    cached = r.get(redis_key)

    if cached:
        medicine = json.loads(cached)  # 字典

    else:
        medicine = Medicine.query.filter_by(名称=medicine_name).first()  # Medicine 对象
        if not medicine:
            return '药材不存在', 404

        medicine = medicine.to_dict()
        r.set(redis_key, json.dumps(medicine, ensure_ascii=False), ex=3600)

    qa_list = QA.query.filter_by(item_type='medicine', item_id=medicine['编号']).order_by(QA.answered_at.desc()).all()
    # 记录浏览量
    view = ViewCount.query.filter_by(item_type='medicine', item_id=medicine['编号']).first()
    if view:
        view.view_count += 1
    else:
        view = ViewCount(item_type='medicine', item_id=medicine['编号'], view_count=1)
        db.session.add(view)
    db.session.commit()
    current_views = view.view_count
    # 登录用户记录浏览历史、收藏状态
    is_favorited = False
    if current_user.is_authenticated:
        # 添加历史记录
        history = History(user_email=current_user.email, item_type='medicine', item_id=medicine['编号'],
                          item_name=medicine['名称'])
        db.session.add(history)
        db.session.commit()
        # 判断是否已收藏
        is_favorited = db.session.query(MedicineFavorite).filter_by(
            email=current_user.email,
            medicine_id=medicine['编号']
        ).first() is not None
    return render_template(
        'medicine_detail.html',
        medicine=medicine,
        item_id=medicine['编号'],
        type='medicine',
        is_favorited=is_favorited,
        current_views=current_views,
        qa_list=qa_list
    )


@public_routes.route('/prescription')
def prescription():
    page = request.args.get('page', 1, type=int)  # 获取当前页码，默认为第 1 页
    per_page = 20  # 每页显示的药材数量

    # 查询数据库，分页获取药材信息
    prescription_query = Prescription.query.with_entities(Prescription.编号, Prescription.名称)
    prescriptions = prescription_query.paginate(page=page, per_page=per_page, error_out=False)  # Pagination 对象

    # 计算总页数
    total_pages = prescriptions.pages

    return render_template(
        'prescription.html',
        prescriptions=prescriptions.items,  # 包含元组的列表
        page=page,
        total_pages=total_pages,
        active_page='prescription'
    )


@public_routes.route('/prescription/<string:prescription_name>')
def prescription_detail(prescription_name):
    prescription = Prescription.query.filter_by(名称=prescription_name).first()
    # 记录浏览量
    view = ViewCount.query.filter_by(item_type='prescription', item_id=prescription.编号).first()
    if view:
        view.view_count += 1
    else:
        view = ViewCount(item_type='prescription', item_id=prescription.编号, view_count=1)
        db.session.add(view)
    db.session.commit()
    current_views = view.view_count
    # 登录用户记录浏览历史、收藏状态
    is_favorited = False
    if current_user.is_authenticated:
        history = History(user_email=current_user.email, item_type='prescription', item_id=prescription.编号,
                          item_name=prescription.名称)
        db.session.add(history)
        db.session.commit()
        is_favorited = db.session.query(PrescriptionFavorite).filter_by(
            email=current_user.email,
            prescription_id=prescription.编号
        ).first() is not None
    return render_template(
        'prescription_detail.html',
        prescription=prescription,
        item_id=prescription.编号,
        type='prescription',
        is_favorited=is_favorited,
        current_views=current_views
    )


@public_routes.route('/disease')
def disease():
    page = request.args.get('page', 1, type=int)  # 获取当前页码，默认为第 1 页
    per_page = 20  # 每页显示的药材数量

    # 查询数据库，分页获取药材信息
    disease_query = Disease.query.with_entities(Disease.编号, Disease.名称)
    diseases = disease_query.paginate(page=page, per_page=per_page, error_out=False)  # Pagination 对象

    # 计算总页数
    total_pages = diseases.pages

    return render_template(
        'disease.html',
        diseases=diseases.items,  # 包含元组的列表
        page=page,
        total_pages=total_pages,
        active_page='disease'
    )
    return render_template('disease.html', active_page='disease')


@public_routes.route('/disease/<string:disease_name>')
def disease_detail(disease_name):
    disease = Disease.query.filter_by(名称=disease_name).first()
    # 记录浏览量
    view = ViewCount.query.filter_by(item_type='disease', item_id=disease.编号).first()
    if view:
        view.view_count += 1
    else:
        view = ViewCount(item_type='disease', item_id=disease.编号, view_count=1)
        db.session.add(view)
    db.session.commit()
    current_views = view.view_count
    # 登录用户记录浏览历史、收藏状态
    is_favorited = False
    if current_user.is_authenticated:
        history = History(user_email=current_user.email, item_type='disease', item_id=disease.编号,
                          item_name=disease.名称)
        db.session.add(history)
        db.session.commit()
        is_favorited = db.session.query(DiseaseFavorite).filter_by(
            email=current_user.email,
            disease_id=disease.编号
        ).first() is not None
    return render_template(
        'disease_detail.html',
        disease=disease,
        item_id=disease.编号,
        type='disease',
        is_favorited=is_favorited,
        current_views=current_views
    )


@public_routes.route('/ai')
def ai():
    return render_template('ai.html', active_page='ai')


@public_routes.route("/recommend", methods=["POST"])
def recommend():
    user_input = request.json.get("input")  # 获取用户输入
    if not user_input:
        return jsonify({"error": "请输入有效的症状描述"}), 400

    # 调用数据准备方法
    disease_data = prepare_disease_data()
    medicine_data = prepare_medicine_data()
    prescription_data = prepare_prescription_data()

    results = match_input_with_data(user_input, disease_data, medicine_data, prescription_data)

    return jsonify(results)
