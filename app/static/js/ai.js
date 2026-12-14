// 等待 DOM 加载完成
document.addEventListener('DOMContentLoaded', () => {
    const symptomInput = document.getElementById('symptomInput');
    const searchButton = document.getElementById('searchButton');
    const results = {
        diseases: document.getElementById('diseases').querySelector('.list'),
        prescriptions: document.getElementById('prescriptions').querySelector('.list'),
        medicines: document.getElementById('medicines').querySelector('.list'),
    };

    // 点击查询按钮时触发事件
    searchButton.addEventListener('click', () => {
        const symptom = symptomInput.value.trim();
        if (!symptom) {
            alert('请输入症状信息！');
            return;
        }

        // 清空之前的结果
        clearResults();

        // 发送请求到后端
        fetch('/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ input: symptom }),
        })
            .then(response => {
                if (!response.ok) {
                    throw new Error('网络请求失败');
                }
                return response.json();
            })
            .then(data => renderResults(data))
            .catch(error => {
                console.error('查询失败:', error);
                alert('查询失败，请稍后重试！');
            });
    });

    // 清空结果区域
    function clearResults() {
        results.diseases.innerHTML = '';
        results.prescriptions.innerHTML = '';
        results.medicines.innerHTML = '';
    }

    // 渲染结果
    function renderResults(data) {
        // 渲染病症
        data.病症.forEach(disease => {
            const listItem = createListItem(`
                <a href="${`/disease/${encodeURIComponent(disease.名称)}`}" target="_blank">
                    <strong>名称：</strong> ${disease.名称}<br>
                    <strong>主要症状：</strong> ${disease.主要症状 || '无'}<br>
                    <strong>中医证型：</strong> ${disease.中医证型 || '无'}<br>
                    <strong>推荐验方：</strong> ${disease.推荐验方.join(', ') || '无'}<br>
                    <strong>推荐药材：</strong> ${disease.推荐药材.join(', ') || '无'}<br>
                    <strong>用药禁忌：</strong> ${disease.用药禁忌 || '无'}<br>
                    <strong>推荐理由：</strong> ${disease.推荐理由 || '无'}
                </a>
            `);
            results.diseases.appendChild(listItem);
        });

        // 渲染验方
        data.验方.forEach(prescription => {
            const listItem = createListItem(`
                <a href="${`/prescription/${encodeURIComponent(prescription.名称)}`}" target="_blank">
                    <strong>名称：</strong> ${prescription.名称}<br>
                    <strong>组成：</strong> ${prescription.组成 || '无'}<br>
                    <strong>主治：</strong> ${prescription.主治 || '无'}<br>
                    <strong>用法：</strong> ${prescription.用法 || '无'}<br>
                    <strong>推荐理由：</strong> ${prescription.推荐理由 || '无'}
                </a>
            `);
            results.prescriptions.appendChild(listItem);
        });

        // 渲染药材
        data.药材.forEach(medicine => {
            const listItem = createListItem(`
                <a href="${`/medicine/${encodeURIComponent(medicine.名称)}`}" target="_blank">
                    <strong>名称：</strong> ${medicine.名称}<br>
                    <strong>主治：</strong> ${medicine.主治 || '无'}<br>
                    <strong>用法用量：</strong> ${medicine.用法用量 || '无'}<br>
                    <strong>注意禁忌：</strong> ${medicine.注意禁忌 || '无'}<br>
                    <strong>推荐理由：</strong> ${medicine.推荐理由 || '无'}
                </a>
            `);
            results.medicines.appendChild(listItem);
        });
    }

    // 创建列表项
    function createListItem(content) {
        const listItem = document.createElement('li');
        listItem.className = 'list-item';
        listItem.innerHTML = content;
        return listItem;
    }
});
