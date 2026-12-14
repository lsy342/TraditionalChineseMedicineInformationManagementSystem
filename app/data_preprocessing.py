import jieba
from sklearn.feature_extraction.text import TfidfVectorizer
from app.models import Disease, Medicine, Prescription


def prepare_disease_data():
    """读取并整理疾病数据"""
    diseases = Disease.query.all()
    disease_data = [
        {
            "名称": disease.名称,
            "主要症状": disease.主要症状,
            "中医证型": disease.中医证型,
            "推荐验方": clean_data(jieba.lcut(disease.推荐验方)),
            "推荐药材": clean_data(jieba.lcut(disease.推荐药材)),
            "用药禁忌": disease.用药禁忌,
        } for disease in diseases
    ]
    return disease_data


def prepare_medicine_data():
    """读取并整理药材数据"""
    medicines = Medicine.query.all()
    medicine_data = [
        {
            "名称": medicine.名称,
            "功效": clean_data(jieba.lcut(medicine.功效)),
            "主治": clean_data(jieba.lcut(medicine.主治)),
            "用法用量": medicine.用法用量,
            "注意禁忌": medicine.注意禁忌,
        } for medicine in medicines
    ]
    return medicine_data


def prepare_prescription_data():
    """读取并整理验方数据"""
    prescriptions = Prescription.query.all()
    prescription_data = [
        {
            "名称": prescription.名称,
            "组成": prescription.组成,
            "主治": clean_data(jieba.lcut(prescription.主治)),
            "用法": prescription.用法,
        } for prescription in prescriptions
    ]
    return prescription_data


# 同义词库（可拓展）
SYNONYMS = {
    "头痛": ["头疼", "头胀"],
    "腹胀": ["腹满", "胀满"],
    "泄泻": ["腹泻", "拉肚子"],
    "发烧": ["发热"],
    "喉咙痛": ["咽痛"]
}

def expand_keywords(keywords):
    """扩展用户关键词为同义词集合"""
    expanded = set(keywords)
    for word in keywords:
        if word in SYNONYMS:
            expanded.update(SYNONYMS[word])
    return expanded

def clean_data(text):
    """去除标点和空格"""
    symbol = ' \t\n\r,.!?:;，。！？：；、'
    return [i for i in text if i not in symbol]

def get_tfidf_scores(text_list, user_input):
    """计算 TF-IDF 相似度得分"""
    corpus = [' '.join(text) if isinstance(text, list) else str(text) for text in text_list]
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus + [user_input])  # TF-IDF 向量化
    user_vec = tfidf_matrix[-1]                                     # 取用户输入的向量
    return (tfidf_matrix[:-1] * user_vec.T).toarray().ravel()       # 点乘计算余弦相似度


def match_input_with_data(user_input, disease_data, medicine_data, prescription_data):
    """
    使用关键词匹配 + TF-IDF 语义相似度 + 权重系统
    """
    # 1. 分词 + 同义词扩展
    raw_keywords = list(jieba.cut(user_input))
    keywords = expand_keywords(raw_keywords)
    keywords = clean_data(keywords)
    print(keywords)

    # 2. 权重配置
    disease_weights = {"名称": 5, "主要症状": 3, "推荐验方": 1, "推荐药材": 1}
    medicine_weights = {"功效": 3, "主治": 2}
    prescription_weights = {"主治": 3}

    # 3. 匹配疾病
    matched_diseases = []
    for data in disease_data:
        score = 0
        match_reason = []

        for field, weight in disease_weights.items():
            content = data.get(field)
            if isinstance(content, list):
                field_words = content
            else:
                field_words = jieba.lcut(str(content))
                field_words = clean_data(field_words)

            match_count = sum(word in keywords for word in field_words)
            if match_count:
                score += match_count * weight
                match_reason.append(f"字段【{field}】匹配了 {match_count} 次")

        if score > 0:
            matched_diseases.append({
                "名称": data["名称"],
                "中医证型": data["中医证型"],
                "主要症状": data["主要症状"],
                "推荐验方": data["推荐验方"],
                "推荐药材": data["推荐药材"],
                "用药禁忌": data["用药禁忌"],
                "分值": score,
                "推荐理由": "；".join(match_reason)
            })

    # 4. 匹配药材（加 TF-IDF）
    matched_medicines = []
    for data in medicine_data:
        fields_text = ' '.join(data.get("功效", [])) + ' ' + ' '.join(data.get("主治", []))
        tfidf_score = get_tfidf_scores([fields_text], user_input)[0]

        score = tfidf_score * 10  # TF-IDF放大系数
        if score > 0:
            matched_medicines.append({
                "名称": data["名称"],
                "主治": data["主治"],
                "用法用量": data["用法用量"],
                "注意禁忌": data["注意禁忌"],
                "分值": round(score, 2),
                "推荐理由": f"语义相似度匹配，得分 {round(score, 2)}"
            })

    # 5. 匹配验方（加 TF-IDF）
    matched_prescriptions = []
    for data in prescription_data:
        text = ' '.join(data.get("主治", []))
        tfidf_score = get_tfidf_scores([text], user_input)[0]

        score = tfidf_score * 10
        if score > 0:
            matched_prescriptions.append({
                "名称": data["名称"],
                "组成": data["组成"],
                "主治": data["主治"],
                "用法": data["用法"],
                "分值": round(score, 2),
                "推荐理由": f"语义相似度匹配，得分 {round(score, 2)}"
            })

    # 6. 排序 + 截断
    matched_diseases = sorted(matched_diseases, key=lambda x: x["分值"], reverse=True)[:3]
    matched_medicines = sorted(matched_medicines, key=lambda x: x["分值"], reverse=True)[:5]
    matched_prescriptions = sorted(matched_prescriptions, key=lambda x: x["分值"], reverse=True)[:5]
    print(matched_diseases)
    print(matched_medicines)
    print(matched_prescriptions)
    return {
        "病症": matched_diseases,
        "药材": matched_medicines,
        "验方": matched_prescriptions,
    }
