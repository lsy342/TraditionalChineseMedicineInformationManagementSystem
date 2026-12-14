// Select elements
const captchaButton = document.querySelector('.button_captcha'); // 获取验证码按钮
const emailInput = document.querySelector('#email'); // 邮箱输入框
let timer = null; // 倒计时定时器

function validateAndSendCaptcha() {
    const email = emailInput.value.trim();

    if (!email) {
        alert('请输入邮箱！');
        return;
    }

    fetch(`/validate_email?email=${encodeURIComponent(email)}`)
        .then(response => response.json())
        .then(data => {
            if (!data.success) {
                alert(data.message); // 邮箱已注册或其他问题
                return;
            }

            sendCaptcha(email);
        })
        .catch(error => {
            console.error('Error validating email:', error);
            alert('验证邮箱时出错，请稍后再试。');
        });
}

function sendCaptcha(email) {
    captchaButton.disabled = true;

    fetch(`/captcha/email?email=${encodeURIComponent(email)}`)
        .then(response => response.json())
        .then(data => {
            if (data.message === 'Captcha sent successfully') {
                alert('验证码已发送，请查收邮件。');
                startTimer(); // Start countdown
            } else {
                alert('验证码发送失败，请稍后再试。');
                captchaButton.disabled = false;
            }
        })
        .catch(error => {
            console.error('Error sending captcha:', error);
            alert('发送验证码时出错，请检查网络连接。');
            captchaButton.disabled = false;
        });
}

function startTimer() {
    let countdown = 60; // 60 seconds

    timer = setInterval(() => {
        if (countdown <= 0) {
            clearInterval(timer);
            captchaButton.disabled = false;
            captchaButton.textContent = '获取验证码';
        } else {
            captchaButton.textContent = `${countdown}秒后重发`;
            countdown--;
        }
    }, 1000);
}

// Event listener for captcha button
captchaButton.addEventListener('click', validateAndSendCaptcha);
