from flask import Blueprint, request, abort, jsonify, current_app
from flask_login import current_user, login_required
from app.models import db, Medicine, Prescription, Disease, User, QA
import os

# 创建管理员路由蓝图
admin_routes = Blueprint('admin', __name__, url_prefix='/admin')

# 药材
@admin_routes.route('/get_medicines')
@login_required
def get_medicines():
    if not current_user.is_admin:
        abort(403)

    try:
        # 分页参数
        page = int(request.args.get('page', 1, type=int))
        per_page = 6
        pagination = Medicine.query.paginate(page=page, per_page=per_page, error_out=False)
        total_pages = pagination.pages
        medicines = [
            {
                "id": medicine.编号,
                "name": medicine.名称,
                "english_name": medicine.英文,
                "alias": medicine.别名,
                "effect": medicine.功效,
                "meridian": medicine.经脉,
                "treatment": medicine.主治,
                "dosage": medicine.用法用量,
                "cautions": medicine.注意禁忌,
                "xingwei": medicine.性味,
                "guijing": medicine.归经
            } for medicine in pagination.items
        ]
        return jsonify({
            "medicines": medicines,
            "total_pages": total_pages,
            "page": page
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@admin_routes.route('/upload_medicine_image', methods=['POST'])
@login_required
def upload_medicine_image():
    file = request.files.get('image')
    medicine_id = request.form.get('id')
    filename = f"{medicine_id}.jpg"
    static_dir = os.path.join(current_app.root_path, 'static', 'images', 'medicine')
    save_path = os.path.join(static_dir, filename)
    file.save(save_path)

    return jsonify({'message': '图片上传成功'})


@admin_routes.route('/update_medicine', methods=['POST'])
@login_required
def update_medicine():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or 'id' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        medicine = Medicine.query.get(data['id'])
        if not medicine:
            return jsonify({"message": "未找到药材"}), 404

        # 更新字段
        medicine.名称 = data.get('名称', medicine.名称)
        medicine.英文 = data.get('英文', medicine.英文)
        medicine.别名 = data.get('别名', medicine.别名)
        medicine.功效 = data.get('功效', medicine.功效)
        medicine.经脉 = data.get('经脉', medicine.经脉)
        medicine.主治 = data.get('主治', medicine.主治)
        medicine.用法用量 = data.get('用法用量', medicine.用法用量)
        medicine.注意禁忌 = data.get('注意禁忌', medicine.注意禁忌)
        medicine.性味 = data.get('性味', medicine.性味)
        medicine.归经 = data.get('归经', medicine.归经)

        db.session.commit()
        return jsonify({"message": "药材更新成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/add_medicine', methods=['POST'])
@login_required
def add_medicine():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or 'name' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        new_medicine = Medicine(
            名称=data['name'],
            英文=data.get('english_name'),
            别名=data.get('alias'),
            功效=data.get('effect'),
            经脉=data.get('meridian'),
            主治=data.get('treatment'),
            用法用量=data.get('dosage'),
            注意禁忌=data.get('cautions'),
            性味=data.get('xingwei'),
            归经=data.get('guijing')
        )
        db.session.add(new_medicine)
        db.session.commit()
        return jsonify({"message": "药材添加成功", "名称": new_medicine.名称}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/delete_medicine', methods=['POST'])
@login_required
def delete_medicine():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or 'id' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        medicine = Medicine.query.get(data['id'])
        if not medicine:
            return jsonify({"message": "未找到药材"}), 404

        db.session.delete(medicine)
        db.session.commit()
        return jsonify({"message": "药材删除成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500

# 验方
@admin_routes.route('/get_prescription')
@login_required
def get_prescription():
    if not current_user.is_admin:
        abort(403)

    try:
        # 分页参数
        page = int(request.args.get('page', 1, type=int))
        per_page = 8
        pagination = Prescription.query.paginate(page=page, per_page=per_page, error_out=False)
        total_pages = pagination.pages
        prescriptions = [
            {
                "编号": prescription.编号,
                "名称": prescription.名称,
                "出处": prescription.出处,
                "组成": prescription.组成,
                "主治": prescription.主治,
                "用法": prescription.用法
            } for prescription in pagination.items
        ]
        return jsonify({
            "prescriptions": prescriptions,
            "total_pages": total_pages,
            "page": page
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@admin_routes.route('/upload_prescription_image', methods=['POST'])
@login_required
def upload_prescription_image():
    file = request.files.get('image')
    prescription_id = request.form.get('id')
    filename = f"{prescription_id}.jpg"
    static_dir = os.path.join(current_app.root_path, 'static', 'images', 'prescription')
    save_path = os.path.join(static_dir, filename)
    print(save_path)
    file.save(save_path)

    return jsonify({'message': '图片上传成功'})


@admin_routes.route('/update_prescription', methods=['POST'])
@login_required
def update_prescription():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or '编号' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        prescription = Prescription.query.get(data['编号'])
        if not prescription:
            return jsonify({"message": "未找到药材"}), 404

        # 更新字段
        prescription.名称 = data.get('名称', prescription.名称)
        prescription.出处 = data.get('出处', prescription.出处)
        prescription.组成 = data.get('组成', prescription.组成)
        prescription.主治 = data.get('主治', prescription.主治)
        prescription.用法 = data.get('用法', prescription.用法)
        db.session.commit()
        return jsonify({"message": "药材更新成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/add_prescription', methods=['POST'])
@login_required
def add_prescription():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or '名称' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        new_prescription = Prescription(
            名称=data['名称'],
            出处=data.get('出处'),
            组成=data.get('组成'),
            主治=data.get('主治'),
            用法=data.get('用法'),
        )
        db.session.add(new_prescription)
        db.session.commit()
        return jsonify({"message": "药材添加成功", "名称": new_prescription.名称}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/delete_prescription', methods=['POST'])
@login_required
def delete_prescription():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or '编号' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        prescription = Prescription.query.get(data['编号'])
        if not prescription:
            return jsonify({"message": "未找到验方"}), 404

        db.session.delete(prescription)
        db.session.commit()
        return jsonify({"message": "验方删除成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500

# 疾病
@admin_routes.route('/get_disease')
@login_required
def get_disease():
    if not current_user.is_admin:
        abort(403)

    try:
        # 分页参数
        page = int(request.args.get('page', 1, type=int))
        per_page = 10
        pagination = Disease.query.paginate(page=page, per_page=per_page, error_out=False)
        total_pages = pagination.pages
        diseases = [
            {
                "编号": disease.编号,
                "名称": disease.名称,
                "主要症状": disease.主要症状,
                "中医证型": disease.中医证型,
                "推荐验方": disease.推荐验方,
                "推荐药材": disease.推荐药材,
                "用药禁忌": disease.用药禁忌
            } for disease in pagination.items
        ]
        return jsonify({
            "diseases": diseases,
            "total_pages": total_pages,
            "page": page
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@admin_routes.route('/upload_disease_image', methods=['POST'])
@login_required
def upload_disease_image():
    file = request.files.get('image')
    disease_id = request.form.get('id')
    filename = f"{disease_id}.jpg"
    static_dir = os.path.join(current_app.root_path, 'static', 'images', 'disease')
    save_path = os.path.join(static_dir, filename)
    print(save_path)
    file.save(save_path)

    return jsonify({'message': '图片上传成功'})


@admin_routes.route('/update_disease', methods=['POST'])
@login_required
def update_disease():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or '编号' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        disease = Disease.query.get(data['编号'])
        if not disease:
            return jsonify({"message": "未找到疾病"}), 404

        # 更新字段
        disease.名称 = data.get('名称', disease.名称)
        disease.主要症状 = data.get('主要症状', disease.主要症状)
        disease.中医证型 = data.get('中医证型', disease.中医证型)
        disease.推荐验方 = data.get('推荐验方', disease.推荐验方)
        disease.推荐药材 = data.get('推荐药材', disease.推荐药材)
        disease.用药禁忌 = data.get('用药禁忌', disease.用药禁忌)
        db.session.commit()
        return jsonify({"message": "疾病更新成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/add_disease', methods=['POST'])
@login_required
def add_disease():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or '名称' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        new_disease = Disease(
            名称=data['名称'],
            主要症状=data.get('主要症状'),
            中医证型=data.get('中医证型'),
            推荐验方=data.get('推荐验方'),
            推荐药材=data.get('推荐药材'),
            用药禁忌=data.get('用药禁忌'),
        )
        db.session.add(new_disease)
        db.session.commit()
        return jsonify({"message": "疾病添加成功", "名称": new_disease.名称}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/delete_disease', methods=['POST'])
@login_required
def delete_disease():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or '编号' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        disease = Disease.query.get(data['编号'])
        if not disease:
            return jsonify({"message": "未找到疾病"}), 404

        db.session.delete(disease)
        db.session.commit()
        return jsonify({"message": "疾病删除成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500

# 用户管理
@admin_routes.route('/get_users')
@login_required
def get_users():
    if not current_user.is_admin:
        abort(403)

    try:
        # 分页参数
        page = int(request.args.get('page', 1, type=int))
        per_page = 10
        pagination = User.query.paginate(page=page, per_page=per_page, error_out=False)
        total_pages = pagination.pages
        users = [
            {
                "email": user.email,
                "username": user.username,
                "password": user.password,
                "is_admin": user.is_admin
            } for user in pagination.items
        ]
        return jsonify({
            "users": users,
            "total_pages": total_pages,
            "page": page
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@admin_routes.route('/update_user', methods=['POST'])
@login_required
def update_user():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    print(data)
    if not data or 'email' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        user = User.query.get(data['email'])
        if not user:
            return jsonify({"message": "未找到用户"}), 404

        # 更新字段
        user.username = data.get('用户名', user.username)
        user.password = data.get('密码', user.password)
        is_admin = data.get('是否为管理员', '否').strip()  # 处理是否为管理员的值
        user.is_admin = True if is_admin == '是' or is_admin == '1' else False
        print(user.username, user.password, user.is_admin)
        db.session.commit()
        return jsonify({"message": "用户信息更新成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/add_user', methods=['POST'])
@login_required
def add_user():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        # 检查是否存在相同邮箱
        if User.query.get(data['email']):
            return jsonify({"message": "该邮箱已被注册"}), 400

        is_admin = data.get('is_admin', '否').strip()  # 默认值为“否”
        new_user = User(
            email=data['email'],
            username=data.get('username', ''),
            password=data['password'],  # 在实际应用中应对密码进行哈希加密
            is_admin=True if is_admin == '是' else False,
        )
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"message": "用户添加成功", "email": new_user.email}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/delete_user', methods=['POST'])
@login_required
def delete_user():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or 'email' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        user = User.query.get(data['email'])
        if not user:
            return jsonify({"message": "未找到用户"}), 404

        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "用户删除成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


# 问答管理
@admin_routes.route('/get_qas')
@login_required
def get_qa():
    if not current_user.is_admin:
        abort(403)

    try:
        # 分页参数
        page = int(request.args.get('page', 1, type=int))
        per_page = 10
        pagination = QA.query.paginate(page=page, per_page=per_page, error_out=False)
        total_pages = pagination.pages
        qas = [
            {
                "id": qa.id,
                "email": qa.email,
                "item_type": qa.item_type,
                "item_id": qa.item_id,
                "question": qa.question,
                "answer": qa.answer,
                "created_at": qa.created_at,
                "answered_at": qa.answered_at
            } for qa in pagination.items
        ]
        return jsonify({
            "qas": qas,
            "total_pages": total_pages,
            "page": page
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@admin_routes.route('/update_qa', methods=['POST'])
@login_required
def update_qa():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or 'id' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        qa = QA.query.get(data['id'])
        if not qa:
            return jsonify({"message": "未找到该问答"}), 404

        qa.question = data.get('question', qa.question)
        qa.answer = data.get('answer', qa.answer)

        # 如果设置了回答内容，则更新时间
        if data.get('answer'):
            from datetime import datetime
            qa.answered_at = datetime.utcnow()

        db.session.commit()
        return jsonify({"message": "问答更新成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_routes.route('/delete_qa', methods=['POST'])
@login_required
def delete_qa():
    if not current_user.is_admin:
        abort(403)

    data = request.get_json()
    if not data or 'id' not in data:
        return jsonify({"message": "缺少必要参数"}), 400

    try:
        qa = QA.query.get(data['id'])
        if not qa:
            return jsonify({"message": "未找到该问答"}), 404

        db.session.delete(qa)
        db.session.commit()
        return jsonify({"message": "问答删除成功"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500
