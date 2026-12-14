// 全局变量
let currentPage3 = 1; // 当前页数
let totalPages3 = 1;  // 总页数

document.addEventListener('DOMContentLoaded', () => {
    fetchQAs(); // 页面加载时获取第一页问答数据

    document.getElementById('qa-table').addEventListener('click', (event) => {
        if (event.target.classList.contains('modify-btn')) {
            const qaId = event.target.dataset.id;
            modifyQA(qaId);
        } else if (event.target.classList.contains('delete-btn')) {
            const qaId = event.target.dataset.id;
            deleteQA(qaId);
        }
    });
});

// 打开问答模态框
window.openQAModal = function ()  {
    document.getElementById('qa-modal').style.display = 'block';
    fetchQAs(); // 加载第一页问答数据
}

// 关闭问答模态框
window.closeQAModal = function ()  {
    document.getElementById('qa-modal').style.display = 'none';
}

// 获取问答数据并渲染表格
function fetchQAs(page = 1) {
    fetch(`/admin/get_qas?page=${page}`)
        .then(response => response.json())
        .then(data => {
            const tbody = document.querySelector('#qa-table tbody');
            tbody.innerHTML = '';

            data.qas.forEach(qa => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${qa.id}</td>
                    <td>${qa.email}</td>
                    <td>${qa.item_type}</td>
                    <td>${qa.item_id}</td>
                    <td>${qa.question}</td>
                    <td>${qa.answer || ''}</td>
                    <td>${qa.created_at}</td>
                    <td>${qa.answered_at || ''}</td>
                    <td>
                        <button class="modify-btn" data-id="${qa.id}">修改</button>
                        <button class="delete-btn" data-id="${qa.id}">删除</button>
                    </td>
                `;
                tbody.appendChild(row);
            });

            currentPage3 = data.page;
            totalPages3 = data.total_pages;
            document.getElementById('current-page').innerText = `第 ${currentPage3} 页 / 共 ${totalPages3} 页`;
        });
}

// 修改问答
function modifyQA(id) {
    const row = document.querySelector(`button[data-id="${id}"]`).closest('tr');
    const questionCell = row.children[4];
    const answerCell = row.children[5];

    const newQuestion = prompt('修改提问内容：', questionCell.textContent);
    const newAnswer = prompt('修改回答内容：', answerCell.textContent);

    fetch('/admin/update_qa', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, question: newQuestion, answer: newAnswer })
    })
        .then(response => response.json())
        .then(data => {
            alert(data.message);
            fetchQAs(currentPage3); // 重新加载当前页
        });
}

// 删除问答
function deleteQA(id) {
    fetch('/admin/delete_qa', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id })
    })
        .then(response => response.json())
        .then(data => {
            alert(data.message);
            fetchQAs(currentPage3);
        });
}

// 分页切换
function changePage3(direction) {
    if (direction === 'lastPage') {
        fetchQAs(totalPages3);
    } else {
        const newPage = currentPage3 + direction;
        if (newPage > 0 && newPage <= totalPages3) {
            fetchQAs(newPage);
        } else {
            alert('已经到达边界页！');
        }
    }
}