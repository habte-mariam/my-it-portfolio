/* Habtie Tesfaw - Modern Custom Alerts & Background 2026 */
document.addEventListener('DOMContentLoaded', () => {

    // 1. Tech Background
    const canvas = document.getElementById('particleCanvas');
    const ctx = canvas.getContext('2d');
    let width, height, centerX, centerY;

    const resize = () => {
        width = canvas.width = window.innerWidth;
        height = canvas.height = window.innerHeight;
        centerX = width / 2;
        centerY = height / 2;
    };
    window.onresize = resize; resize();

    let angle = 0;
    function draw() {
        ctx.clearRect(0, 0, width, height);
        angle += 0.002;
        for (let i = 0; i < 3; i++) {
            ctx.beginPath();
            ctx.arc(centerX, centerY, (150 + i * 100), angle * (i + 1), angle * (i + 1) + Math.PI * 1.5);
            ctx.strokeStyle = `rgba(56, 189, 248, ${0.1 - i * 0.02})`;
            ctx.stroke();
        }
        requestAnimationFrame(draw);
    }
    draw();

    // 2. Custom Alert Function
    const alertBox = document.getElementById('customAlert');
    const alertMsg = document.getElementById('alertMessage');

    window.showAlert = (msg) => {
        alertMsg.textContent = msg;
        alertBox.style.display = 'flex';
        setTimeout(() => { alertBox.classList.add('show'); }, 10);
    };

    window.closeAlert = () => {
        alertBox.classList.remove('show');
        setTimeout(() => { alertBox.style.display = 'none'; }, 400);
    };

    // 3. Interactions
    const photoAlerts = [
        "አይዞህ! 360 ዲግሪ መዞር እችላለሁ! 🌀",
        "IT Support ነኝ እንጂ ፎቶ ሞዴል አይደለሁም! 💻",
        "ሀብቴ ተስፋው እባላለሁ፣ ስራ ላይ ነኝ! ✨"
    ];

    const cardAlerts = {
        'services': "ምርጥ አፕሊኬሽን ይፈልጋሉ? ትክክለኛው ቦታ ላይ ነዎት! 🚀",
        'about': "ከዋቸሞ እስከ ጋምቤላ - የቴክኖሎጂ ጉዞዬን እያዩ ነው! 🎓",
        'skills': "እነዚህን Tools ተጠቅሜ ማንኛውንም ሲስተም መስራት እችላለሁ! 🛠️",
        'projects': "ለዩኒቨርሲቲ እና ለግል የሰራኋቸው ምርጥ ስራዎች! 💡",
        'contact': "መልዕክትህን በጉጉት እጠብቃለሁ፣ ቶሎ እመልሳለሁ! 📩"
    };

    // ፎቶው ላይ ሽክርክሪት + Alert
    const heroImg = document.querySelector('.hero-img');
    if (heroImg) {
        heroImg.onclick = () => {
            heroImg.classList.add('spin-active');
            showAlert(photoAlerts[Math.floor(Math.random() * photoAlerts.length)]);
            setTimeout(() => heroImg.classList.remove('spin-active'), 1000);
        };
    }

    // ካርዶቹ ላይ Alert (Input ወይም Button ላይ ሲሆን እንዳይሰራ ተደርጓል)
    document.querySelectorAll('.card').forEach(card => {
        card.onclick = (e) => {
            // የተነካው ነገር ጽሁፍ መጻፊያ ወይም አዝራር ከሆነ Alert አታሳይ
            const forbiddenTags = ['INPUT', 'TEXTAREA', 'BUTTON', 'A', 'I'];
            if (forbiddenTags.includes(e.target.tagName)) {
                return;
            }

            const msg = cardAlerts[card.id] || "ሀብቴ ተስፋው - IT Professional";
            showAlert(msg);
        };
    });

    // 4. Typewriter
    const tw = document.querySelector('.typewriter');
    const roles = ["IT Professional", "Software Developer", "Flutter Expert"];
    let r = 0, c = 0, del = false;
    function type() {
        if (!tw) return;
        const full = roles[r];
        tw.textContent = del ? full.substring(0, c--) : full.substring(0, c++);
        if (!del && c > full.length) { del = true; setTimeout(type, 2000); }
        else if (del && c < 0) { del = false; r = (r + 1) % roles.length; setTimeout(type, 500); }
        else setTimeout(type, del ? 50 : 150);
    }
    type();
});