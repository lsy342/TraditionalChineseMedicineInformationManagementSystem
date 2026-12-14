// 全局变量
let currentPage = 1; // 当前页数
let totalPages = 1;  // 总页数

document.addEventListener('DOMContentLoaded', () => {
    fetchMedicines(); // 页面加载时获取第一页药材数据

    document.getElementById('admin-table').addEventListener('click', (event) => {
        if (event.target.classList.contains('modify-btn')) {
            const id = event.target.dataset.id; // 获取药材 ID
            modifyMedicine(id); // 调用修改函数
        } else if (event.target.classList.contains('delete-btn')) {
            const id = event.target.dataset.id; // 获取药材 ID
            deleteMedicine(id); // 调用删除函数
        }
    });
});

// 打开模态框
function openAdminModal() {
    document.getElementById('admin-modal').style.display = 'block';
    fetchMedicines(); // 加载第一页药材数据
}

// 关闭模态框
function closeAdminModal() {
    document.getElementById('admin-modal').style.display = 'none';
}

// 获取药材数据并渲染表格
function fetchMedicines(page = 1) {
    fetch(`/admin/get_medicines?page=${page}`)
        .then(response => response.json())
        .then(data => {
            const tbody = document.querySelector('#admin-table tbody');
            tbody.innerHTML = ''; // 清空表格

            data.medicines.forEach(medicine => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${medicine.id}</td>
                    <td>${medicine.name}</td>
                    <td>${medicine.english_name}</td>
                    <td>${medicine.alias}</td>
                    <td>${medicine.effect}</td>
                    <td>${medicine.meridian}</td>
                    <td>${medicine.treatment}</td>
                    <td>${medicine.dosage}</td>
                    <td>${medicine.cautions}</td>
                    <td>${medicine.xingwei}</td>
                    <td>${medicine.guijing}</td>
                    <td><img src="../static/images/medicine/${medicine.id}.jpg?t=${Date.now()}" width="60"></td>
                    <td>
                        <button class="modify-btn" data-id="${medicine.id}">修改</button>
                        <button class="update-img-btn" data-id="${medicine.id}">更新图片</button>
                        <button class="delete-btn" data-id="${medicine.id}">删除</button>
                    </td>
                `;
                tbody.appendChild(row);
            });

            currentPage = data.page;
            totalPages = data.total_pages;
            document.getElementById('current_page').innerText = `第 ${currentPage} 页 / 共 ${totalPages} 页`;
        });
}

// 修改药材信息
function modifyMedicine(id) {
    const row = document.querySelector(`[data-id='${id}']`).closest('tr');
    const fields = ['名称', '英文', '别名', '功效', '经脉', '主治', '用法用量', '注意禁忌', '性味', '归经'];
    const updatedData = {}; // 用于存储修改后的数据

    fields.forEach((field, index) => {
        const cell = row.children[index + 1]; // 获取对应单元格
        const currentValue = cell.textContent; // 当前值
        const newValue = prompt(`修改 ${field}:`, currentValue); // 弹出输入框

        if (newValue !== null) { // 如果用户点击“取消”，跳过该字段
            updatedData[field] = newValue;
        } else {
            updatedData[field] = currentValue; // 保留原值
        }
    });

    // 提交修改
    fetch('/admin/update_medicine', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, ...updatedData })
    })
        .then(response => response.json())
        .then(data => {
            alert(data.message); // 显示结果
            fetchMedicines(currentPage); // 重新加载当前页数据
        });
}

// 新增药材
function addRow() {
    // 定义药材字段
    const fields = [
        { key: 'name', label: '药材名称' },
        { key: 'english_name', label: '英文名称' },
        { key: 'alias', label: '别名' },
        { key: 'effect', label: '功效' },
        { key: 'meridian', label: '经脉' },
        { key: 'treatment', label: '主治' },
        { key: 'dosage', label: '用法用量' },
        { key: 'cautions', label: '注意禁忌' },
        { key: 'xingwei', label: '性味' },
        { key: 'guijing', label: '归经' }
    ];

    const newMedicine = {};

    // 逐一提示用户输入每个字段的值
    for (const field of fields) {
        const value = prompt(`请输入${field.label}:`);
        if (value === null) {
            alert('新增操作已取消');
            return;
        }
        newMedicine[field.key] = value.trim();
    }

    // 提交新增请求
    fetch('/admin/add_medicine', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newMedicine)
    })
        .then(response => response.json())
        .then(data => {
            alert(data.message); // 显示新增结果
            fetchMedicines(currentPage); // 重新加载当前页数据
        })
        .catch(error => {
            console.error('新增失败:', error);
            alert('新增失败，请检查网络或重试！');
        });
}

// 删除药材
function deleteMedicine(id) {
    fetch('/admin/delete_medicine', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id })})
        .then(response => response.json())
        .then(data => {
            alert(data.message); // 显示删除结果
            fetchMedicines(currentPage); // 重新加载当前页数据
        });
}

// 分页切换
function changePage(direction) {
    if (direction == 'lastPage') {
        fetchMedicines(totalPages);
    }
    else {
        const newPage = currentPage + direction;
        if (newPage > 0 && newPage <= totalPages) {
            fetchMedicines(newPage);
        } else {
            alert('已经到达边界页！');
        }
    }
}

document.getElementById('admin-table').addEventListener('click', (event) => {
    if (event.target.classList.contains('update-img-btn')) {
        const medicineId = event.target.dataset.id;
        const uploader = document.getElementById('image-uploader');

        uploader.onchange = () => {
            const file = uploader.files[0];
            if (file) {
                const formData = new FormData();
                formData.append('image', file);
                formData.append('id', medicineId);

                fetch('/admin/upload_medicine_image', {
                    method: 'POST',
                    body: formData
                })
                .then(res => res.json())
                .then(data => {
                    alert(data.message);
                    fetchMedicines(currentPage); // 重新加载数据
                });
            }
        };

        uploader.click(); // 触发文件选择
    }
});