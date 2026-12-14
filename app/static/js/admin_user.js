// 全局变量
let currentPage2 = 1; // 当前页数
let totalPages2 = 1;  // 总页数

document.addEventListener('DOMContentLoaded', () => {
    fetchUsers(); // 页面加载时获取第一页用户数据

    document.getElementById('user-table').addEventListener('click', (event) => {
        if (event.target.classList.contains('modify-btn')) {
            const 用户邮箱 = event.target.dataset.email; // 获取用户邮箱
            modifyUser(用户邮箱); // 调用修改函数
        } else if (event.target.classList.contains('delete-btn')) {
            const 用户邮箱 = event.target.dataset.email; // 获取用户邮箱
            deleteUser(用户邮箱); // 调用删除函数
        }
    });
});

// 打开模态框
window.openUserModal = function ()  {
    document.getElementById('user-modal').style.display = 'block';
    fetchUsers(); // 加载第一页用户数据
}

// 关闭模态框
window.closeUserModal = function () {
    document.getElementById('user-modal').style.display = 'none';
}

// 获取用户数据并渲染表格
function fetchUsers(page = 1) {
    fetch(`/admin/get_users?page=${page}`)
        .then(response => response.json())
        .then(data => {
            const tbody = document.querySelector('#user-table tbody');
            tbody.innerHTML = ''; // 清空表格

            data.users.forEach(user => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${user.email}</td>
                    <td>${user.username}</td>
                    <td>${user.password}</td>
                    <td>${user.is_admin ? '是' : '否'}</td>
                    <td>
                        <button class="modify-btn" data-email="${user.email}">修改</button>
                        <button class="delete-btn" data-email="${user.email}">删除</button>
                    </td>
                `;
                tbody.appendChild(row);
            });

            currentPage2 = data.page;
            totalPages2 = data.total_pages;
            document.getElementById('current-page').innerText = `第 ${currentPage2} 页 / 共 ${totalPages2} 页`;
        });
}

// 修改用户信息
function modifyUser(email) {
    const row = document.querySelector(`[data-email='${email}']`).closest('tr');
    const fields = ['用户名', '密码', '是否为管理员'];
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
    fetch('/admin/update_user', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, ...updatedData })
    })
        .then(response => response.json())
        .then(data => {
            alert(data.message); // 显示结果
            fetchUsers(currentPage2); // 重新加载当前页数据
        });
}

// 新增用户
function addUser() {
    const fields = [
        { key: 'email', label: '邮箱' },
        { key: 'username', label: '用户名' },
        { key: 'password', label: '密码' },
        { key: 'is_admin', label: '是否为管理员 (是/否)' },
    ];

    const newUser = {};

    // 逐一提示用户输入每个字段的值
    for (const field of fields) {
        const value = prompt(`请输入${field.label}:`);
        if (value === null) {
            alert('新增操作已取消');
            return;
        }
        newUser[field.key] = value.trim();
    }

    // 提交新增请求
    fetch('/admin/add_user', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newUser)
    })
        .then(response => response.json())
        .then(data => {
            alert(data.message); // 显示新增结果
            fetchUsers(currentPage2); // 重新加载当前页数据
        })
        .catch(error => {
            console.error('新增失败:', error);
            alert('新增失败，请检查网络或重试！');
        });
}

// 删除用户
function deleteUser(email) {
    fetch('/admin/delete_user', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email })
    })
        .then(response => response.json())
        .then(data => {
            alert(data.message); // 显示删除结果
            fetchUsers(currentPage2); // 重新加载当前页数据
        });
}

// 分页切换
function changePage2(direction) {
    if (direction == 'lastPage') {
        fetchUsers(totalPages2);
    } else {
        const newPage = currentPage2 + direction;
        if (newPage > 0 && newPage <= totalPages2) {
            fetchUsers(newPage);
        } else {
            alert('已经到达边界页！');
        }
    }
}
