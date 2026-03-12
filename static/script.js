/* Habtie Tesfaw - Modern Custom Alerts, Background & Auto-Logic 2026 */
document.addEventListener('DOMContentLoaded', () => {

    // 1. Tech Background (Animated Circles) - Reduced CPU usage
    const canvas = document.getElementById('particleCanvas');
    if (canvas) {
        const ctx = canvas.getContext('2d');
        let width, height, centerX, centerY;

        const resize = () => {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
            centerX = width / 2;
            centerY = height / 2;
        };
        window.addEventListener('resize', resize, { passive: true });
        resize();

        let angle = 0;
        function draw() {
            ctx.clearRect(0, 0, width, height);
            angle += 0.0015; // Slightly slower for smoother feel
            for (let i = 0; i < 3; i++) {
                ctx.beginPath();
                ctx.arc(centerX, centerY, (150 + i * 100), angle * (i + 1), angle * (i + 1) + Math.PI * 1.5);
                ctx.strokeStyle = `rgba(56, 189, 248, ${0.08 - i * 0.02})`;
                ctx.lineWidth = 1.5;
                ctx.stroke();
            }
            requestAnimationFrame(draw);
        }
        draw();
    }

    // 2. Custom Alert Logic
    const alertBox = document.getElementById('customAlert');
    const alertMsg = document.getElementById('alertMessage');

    window.showAlert = (msg) => {
        if (!alertBox || !alertMsg) return;
        alertMsg.textContent = msg;
        alertBox.style.display = 'flex';
        setTimeout(() => {
            alertBox.classList.add('show');
        }, 10);
    };

    window.closeAlert = () => {
        if (!alertBox) return;
        alertBox.classList.remove('show');
        setTimeout(() => { alertBox.style.display = 'none'; }, 400);
    };

    // 3. Variety Messages (አጭር ተደርገው የተስተካከሉ)
    const messages = [
        "አትንኩኝ አልኩ እኮ! 😠", "ኧረ ተው ስራ ላይ ነኝ! 👨‍💻", "አሁንም? እስኪ ሌላ ቦታ ንካ! 😂",
        "ይህ ካርድ Glassmorphism ይባላል! ✨", "Flutter የኔ ምርጥ ጓደኛ ነው! 💙", "Dart ታውቃለህ? 🎯",
        "Wachemo ዩኒቨርሲቲን ታውቃለህ? 🎓", "ጋምቤላ ላይ ኢንተርኔት እንዴት ነው? 🌍", "IT Support ማለት እኔ ነኝ! 💻",
        "ሲስተምህ ተበላሽቷል? ጠይቀኝ! 🛠️", "የ CV Maker Pro ባለቤት ነኝ! 📱", "Supabase ከ Firebase ይሻላል? ⚡",
        "Clean Code መጻፍ የህይወት ግቤ ነው! 🧹", "የ Procurement ሲስተም ሰርቻለሁ! 📊", "Python ወይስ Dart? 🐍",
        "አትጫወትብኝ! ኮድ እየጻፍኩ ነው! ⌨️", "Vercel ፍጥነትን ይሰጣል! 🚀", "Frontend መስራት ደስ ይላል! 🎨",
        "Backend ላይ SQL እጠቀማለሁ! 🗄️", "ሀብቴ ተስፋው እባላለሁ! 👋", "አንተን ማን ጠራህ? 😂",
        "ይህን በተን ለምን ነካኸው? 🤔", "እሺ አሁን ይበቃል፣ ሂድና ስራ! 🚶‍♂️", "እባክህ ፎቶዬን አትንካው! 🖼️",
        "IT ጥበብ ነው፣ ለሚችልበት! 🎭", "በቅርቡ አዲስ አፕ እለቃለሁ! 🔔", "ኢትዮጵያ በቴክኖሎጂ ታድጋለች! 🇪🇹",
        "GitGuardian API Keyዬን ጠብቆልኛል! 🔐", "Security ላይ ጥንቁቅ ነኝ! 🛡️", "Resumeህን ሰርተሃል? 📄",
        "ምርጥ ፖርትፎሊዮ ይፈልጋሉ? 💼", "AI የወደፊት ጉዟችን ነው! 🤖", "Gemini API ተጠቅመህ ታውቃለህ? 🧠",
        "አትንኩኝ እያልኩ ደጋገምክ እኮ! 🙄", "ምንም የለም እዚህ ጋር! ❌", "እስኪ ወደ ታች ውረድና Projects እይ! 👇",
        "ስራ ካለህ Contact ገጽ ላይ ጻፍልኝ! 📩", "የ IT ፎርሙላን ታውቃለህ? 🧪", "Debug ማድረግ ሰልችቶኛል! 🐛",
        "ለሊት መስራት እወዳለሁ! 🌙", "ቡና መጠጣት ለ IT ሰው ግድ ነው! ☕", "እንግሊዝኛ ወይስ አማርኛ? 🗣️",
        "አሁን 50 መልዕክት ሊሞላ ነው! 🎊", "ሀብቴ - IT Professional! ✨", "አሁንም እየነካኸኝ ነው? 😲",
        "በቃ አረፍ በል ትንሽ! 🛋️", "ኮምፒውተርህ ቫይረስ እንዳይዝበት! 🦠", "Hardware ጥገናም እችላለሁ! 🔧",
        "እንኳን በደህና መጣህ ወደ ዌብሳይቴ! 🙏", "መልካም ጊዜ ይሁንልህ! 🌈", "Error 404: ሀብቴ አልተገኘም! (ቀልድ ነው) 😂",
        "Internet የለም ቢባል ምን ታደርጋለህ? 😱",
        "WiFi Password ለመለመን አታፍርም አይደል? 📶",
        "ኮድ መጻፍ ልክ እንደ መኪና መንዳት ነው! 🚗",
        "ስማርት ስልክህ ካንተ በላይ ስማርት ነው? 📱",
        "IT ሰው ካልሆንክ ይሄን አትነካካ! ⚠️",
        "Habtie Tesfaw - Full Stack Developer! ✨",
        "JavaScript ለምን እንዲህ ከባድ ሆነ? 😫",
        "Bug ሲገኝ ደስ ይላል፣ Fix ሲሆን ደግሞ ይበልጣል! 🐛",
        "አፕሊኬሽንህ Crash ካደረገ 'Restart' አድርገው! 🔄",
        "Windows ወይስ Linux? ምርጫው ያንተ ነው! 🐧",
        "MacBook ይኖርህ ይሆን? 💻",
        "AI ስራችንን ይወስድብናል? አይመስለኝም! 🤖",
        "ትላንት በህልሜ ኮድ ስጽፍ አደርኩ! 💤",
        "የኔ ምርጥ ቋንቋ Dart ነው! 🎯",
        "GitHub ላይ ኮከብ ስጠኝ! ⭐",
        "IT Support ማለት የሰዎችን ህይወት ማቅለል ነው! 🤝",
        "የኔ ዌብሳይት ፈጣን ነው አይደል? ⚡",
        "Data Science መማር ትፈልጋለህ? 📊",
        "Cyber Security በጣም ወሳኝ ነው! 🛡️",
        "Habtie Tesfaw - IT Professional since 2024! 🎓",
        "አሁን መቶ ሊሞላ ነው፣ አትንካኝ በቃ! 🛑",
        "ይህ መልዕክት ለተጠቃሚው ክብር የተጻፈ ነው! 🙏",
        "የኮምፒውተር ሳይንስ ፍቅር ነው! ❤️",
        "Frontend ዲዛይን ላይ ጎበዝ ነኝ! 🎨",
        "Backend ሲስተም በ Supabase የተገነባ ነው! 🗄️",
        "Flask የ Python ምርጥ ስጦታ ነው! 🐍",
        "Vercel Deployment አሪፍ ነው! 🚀",
        "ዛሬ ምን አዲስ ነገር ተማርክ? 🧠",
        "IT Professional መሆን ታላቅ ኩራት ነው! 🏅",
        "ለማንኛውም ሲስተም እኔን ጥራኝ! 📞",
        "የ procurement system በ PHP ሰርቼ አውቃለሁ! 🐘",
        "Flutter ስትጠቀም ደስ ይላል! 💙",
        "ስራህን በቴክኖሎጂ ቀይረው! 🔄",
        "ወደ ፊት ብዙ ስራዎች እሰራለሁ! 🔮",
        "Habtie - ሰራተኛ እና ታታሪ! 💪",
        "አትንኩኝ ያልኩት ለጨዋታ ነው! 😉",
        "የቴክኖሎጂ አለም ሰፊ ነው! 🌌",
        "አዳዲስ ቋንቋዎችን መማር አቁመህ ታውቃለህ? 📚",
        "ኮድ መጻፍ ማለት ችግር መፍታት ነው! 🧩",
        "ሲስተምህ ከዘገየ መፍትሄው እኔ ጋር ነው! ⏱️",
        "የዌብሳይትህ ደህንነት ተጠብቋል? 🔒",
        "Cloud Computing የወደፊት ጉዟችን ነው! ☁️",
        "Habtie - የ IT አማካሪዎ! 💼",
        "በቴክኖሎጂ ዓለም የሁልጊዜ ተማሪ ነኝ! 🎓",
        "IT የህይወታችን አካል ሆኗል! 🌐",
        "መልካም እድል ለሁላችንም! 🍀",
        "የኔ አላማ ሰዎችን መርዳት ነው! 🤝",
        "አሁን 100 ሆነ! በቃ አረፍ በል! 🎉",
        "Habtie - Gambella, Ethiopia! 🇪🇹"
    ];

    // 4. "Don't Touch" Button Injection (ለአዳዲስ ካርዶችም ጭምር)
    const injectButtons = () => {
        document.querySelectorAll('.card').forEach(card => {
            if (!card.querySelector('.dont-touch-btn')) {
                const btn = document.createElement('button');
                btn.innerHTML = "Don't Touch 🚫";
                btn.className = "dont-touch-btn";
                btn.onclick = (e) => {
                    e.stopPropagation();
                    const randomMsg = messages[Math.floor(Math.random() * messages.length)];
                    showAlert(randomMsg);
                };
                card.appendChild(btn);
            }
        });
    };
    injectButtons();

    // 5. Hero Photo Spin
    const heroImg = document.querySelector('.hero-img');
    if (heroImg) {
        heroImg.onclick = () => {
            heroImg.classList.add('spin-active');
            showAlert("አይዞህ! 360 ዲግሪ መዞር እችላለሁ! 🌀");
            setTimeout(() => heroImg.classList.remove('spin-active'), 1000);
        };
    }

    // 6. Typewriter Effect
    const tw = document.querySelector('.typewriter');
    const roles = ["IT Professional", "Software Developer", "Flutter Expert", "Tech Blogger"];
    let r = 0, c = 0, del = false;

    function type() {
        if (!tw) return;
        const full = roles[r];
        tw.textContent = del ? full.substring(0, c--) : full.substring(0, c++);

        if (!del && c > full.length) {
            del = true;
            setTimeout(type, 2000);
        } else if (del && c < 0) {
            del = false;
            r = (r + 1) % roles.length;
            setTimeout(type, 500);
        } else {
            setTimeout(type, del ? 50 : 150);
        }
    }
    type();

    // 7. Smooth Scroll for Nav Links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            document.querySelector(this.getAttribute('href')).scrollIntoView({
                behavior: 'smooth'
            });
        });
    });
});