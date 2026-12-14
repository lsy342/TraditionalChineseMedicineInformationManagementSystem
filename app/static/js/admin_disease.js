// 全局变量
let currentPage = 1; // 当前页数
let totalPages = 1;  // 总页数

document.addEventListener('DOMContentLoaded', () => {
    fetchMedicines(); // 页面加载时获取第一页验方数据

    document.getElementById('admin-table').addEventListener('click', (event) => {
        if (event.target.classList.contains('modify-btn')) {
            const 编号 = event.target.dataset.id; // 获取药材 编号
            modifyMedicine(编号 ); // 调用修改函数
        } else if (event.target.classList.contains('delete-btn')) {
            const 编号 = event.target.dataset.id; // 获取药材 编号
            deleteMedicine(编号); // 调用删除函数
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
    fetch(`/admin/get_disease?page=${page}`)
        .then(response => response.json())
        .then(data => {
            const tbody = document.querySelector('#admin-table tbody');
            tbody.innerHTML = ''; // 清空表格

            data.diseases.forEach(disease => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${disease.编号}</td>
                    <td>${disease.名称}</td>
                    <td>${disease.主要症状}</td>
                    <td>${disease.中医证型}</td>
                    <td>${disease.推荐验方}</td>
                    <td>${disease.推荐药材}</td>
                    <td>${disease.用药禁忌}</td>
                    <td><img src="../static/images/disease/${disease.编号}.jpg?t=${Date.now()}" width="60"></td>
                    <td>
                        <button class="modify-btn" data-id="${disease.编号}">修改</button>
                        <button class="update-img-btn" data-id="${disease.编号}">更新图片</button>
                        <button class="delete-btn" data-id="${disease.编号}">删除</button>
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
function modifyMedicine(id ) {
    const row = document.querySelector(`[data-id='${id}']`).closest('tr');
    const fields = ['名称', '主要症状', '中医证型', '推荐验方', '推荐药材', '用药禁忌'];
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
    fetch('/admin/update_disease', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 编号: id, ...updatedData })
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
        { key: '名称', label: '名称' },
        { key: '主要症状', label: '主要症状' },
        { key: '中医证型', label: '中医证型' },
        { key: '推荐验方', label: '推荐验方' },
        { key: '推荐药材', label: '推荐药材' },
        { key: '用药禁忌', label: '用药禁忌' },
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
    fetch('/admin/add_disease', {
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
    fetch('/admin/delete_disease', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 编号: id })
    })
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
    } else {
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

                fetch('/admin/upload_disease_image', {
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