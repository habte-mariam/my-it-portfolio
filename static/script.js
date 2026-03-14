/* Habtie Tesfaw - Modern Custom Alerts, Background & Security Logic 2026 */
function showCvUpdateMessage() {
    const modal = document.getElementById('cv-popup');
    if (modal) {
        modal.style.display = 'block';
    }
}

// ፖፓፑን ለመዝጋት (የ 'X' ምልክቷን ስትነካ)
function closeCvPopup() {
    const modal = document.getElementById('cv-popup');
    if (modal) {
        modal.style.display = 'none';
    }
}
// እነዚህ ፋንክሽኖች ከላይ (Global) መሆን አለባቸው HTML ላይ onclick እንዲሰሩ
console.log("Script.js loaded successfully!");
function showCvUpdateMessage() {
    console.log("Button clicked!"); // ይህ በ F12 Console ላይ መታየት አለበት
    const modal = document.getElementById('cv-popup');
    if (modal) {
        modal.style.display = 'flex'; // 'block' የነበረውን ወደ 'flex' ቀይረው
        modal.style.zIndex = '10001';
    } else {
        alert("CV is currently being updated!"); // Modal ካልተገኘ ይሄ ይመጣል
    }
}

window.closeCvPopup = function () {
    const modal = document.getElementById('cv-popup');
    if (modal) modal.style.display = 'none';
};

document.addEventListener('DOMContentLoaded', () => {

    // -// --- 1. Modern 3D Tech Background (Floating Particles) ---
    const canvas = document.getElementById('particleCanvas');
    if (canvas) {
        const ctx = canvas.getContext('2d');
        let width, height, particles = [];

        const resize = () => {
            width = canvas.width = window.innerWidth;
            height = canvas.height = window.innerHeight;
        };
        window.addEventListener('resize', resize);
        resize();

        // የነጥቦቹ ብዛት (በጣም እንዳይበዛ 80 ይበቃል)
        const particleCount = 80;

        class Particle {
            constructor() {
                this.init();
            }
            init() {
                this.x = Math.random() * width;
                this.y = Math.random() * height;
                this.z = Math.random() * width; // 3D ጥልቀት ለመስጠት
                this.vx = (Math.random() - 0.5) * 0.5;
                this.vy = (Math.random() - 0.5) * 0.5;
            }
            update() {
                this.x += this.vx;
                this.y += this.vy;

                if (this.x < 0 || this.x > width) this.vx *= -1;
                if (this.y < 0 || this.y > height) this.vy *= -1;
            }
            draw() {
                // ለ 3D ውጤት መጠናቸውን እንደ ርቀታቸው መቀየር
                let size = (width / (this.z + width)) * 2;
                let opacity = size / 2;

                ctx.beginPath();
                ctx.arc(this.x, this.y, size, 0, Math.PI * 2);
                ctx.fillStyle = `rgba(56, 189, 248, ${opacity})`;
                ctx.fill();
            }
        }

        for (let i = 0; i < particleCount; i++) particles.push(new Particle());

        function animate() {
            ctx.clearRect(0, 0, width, height);

            particles.forEach((p, index) => {
                p.update();
                p.draw();

                // ነጥቦቹን በመስመር ማገናኘት (የመረብ ውጤት ለመስጠት)
                for (let j = index + 1; j < particles.length; j++) {
                    let p2 = particles[j];
                    let dist = Math.hypot(p.x - p2.x, p.y - p2.y);
                    if (dist < 120) {
                        ctx.beginPath();
                        ctx.moveTo(p.x, p.y);
                        ctx.lineTo(p2.x, p2.y);
                        ctx.strokeStyle = `rgba(56, 189, 248, ${0.15 - dist / 120})`;
                        ctx.lineWidth = 0.5;
                        ctx.stroke();
                    }
                }
            });
            requestAnimationFrame(animate);
        }
        animate();
    }

    // --- 2. Custom Alert Logic (Global functions) ---
    const alertBox = document.getElementById('customAlert');
    const alertMsg = document.getElementById('alertMessage');
    const alertProgress = document.getElementById('alertProgress');
    let alertTimer;

    window.showAlert = (msg, isError = false) => {
        if (!alertBox || !alertMsg || !alertProgress) return;

        clearTimeout(alertTimer);

        // Progress bar reset
        alertProgress.style.transition = 'none';
        alertProgress.style.width = '100%';

        alertMsg.textContent = msg;
        alertMsg.style.color = isError ? "#ef4444" : "#38bdf8";

        alertBox.style.display = 'flex';

        setTimeout(() => {
            alertBox.classList.add('show');
            alertProgress.style.transition = 'width 5s linear';
            alertProgress.style.width = '0%';
        }, 50);

        alertTimer = setTimeout(() => {
            window.closeAlert();
        }, 5000);
    };

    window.closeAlert = () => {
        if (!alertBox) return;
        clearTimeout(alertTimer);
        alertBox.classList.remove('show');
        setTimeout(() => {
            alertBox.style.display = 'none';
        }, 400);
    };
    // --- 3. Flash Message Logic (ለ Backend ማሳወቂያዎች) ---
    const flash = document.querySelector('.flash-msg');
    const flashBar = document.querySelector('.flash-progress-bar');

    if (flash) {
        // ገጹ እንደተከፈተ መልዕክቱን በ Bounce አሳይ
        setTimeout(() => {
            flash.classList.add('show');

            // ፕሮግረስ ባሩን ማስጀመር (ወደ 0 እንዲቀንስ ማድረግ)
            if (flashBar) {
                flashBar.style.transition = 'none';
                flashBar.style.width = '100%';

                setTimeout(() => {
                    flashBar.style.transition = 'width 4s linear';
                    flashBar.style.width = '0%';
                }, 100);
            }
        }, 100);

        // ከ 4 ሰከንድ በኋላ መልዕክቱን በራሱ እንዲጠፋ ማድረግ
        setTimeout(() => {
            flash.classList.remove('show');
        }, 4000);
    }
    // --- 3. Security Logic: Anti-Phishing ---
    const contactForm = document.getElementById('contact-form');
    if (contactForm) {
        contactForm.addEventListener('submit', (e) => {
            const messageInput = contactForm.querySelector('textarea');
            const messageValue = messageInput ? messageInput.value.toLowerCase() : "";
            const forbiddenPatterns = ['http://', 'https://', '.exe', '.zip', '.sh', '.bat', 'password', 'login'];

            if (forbiddenPatterns.some(pattern => messageValue.includes(pattern))) {
                e.preventDefault();
                window.showAlert("ደህንነት፡ እባክህ ሊንክ ወይም ፋይሎችን አትላክ! 🛡️", true);
            }
        });
    }
    // 4. Variety Messages (አዝናኝ መልዕክቶች)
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
        "Internet የለም ቢባል ምን ታደርጋለህ? 😱", "WiFi Password ለመለመን አታፍርም አይደል? 📶",
        "ኮድ መጻፍ ልክ እንደ መኪና መንዳት ነው! 🚗", "ስማርት ስልክህ ካንተ በላይ ስማርት ነው? 📱",
        "IT ሰው ካልሆንክ ይሄን አትነካካ! ⚠️", "Habtie Tesfaw - Full Stack Developer! ✨",
        "JavaScript ለምን እንዲህ ከባድ ሆነ? 😫", "Bug ሲገኝ ደስ ይላል፣ Fix ሲሆን ደግሞ ይበልጣል! 🐛",
        "አፕሊኬሽንህ Crash ካደረገ 'Restart' አድርገው! 🔄", "Windows ወይስ Linux? ምርጫው ያንተ ነው! 🐧",
        "MacBook ይኖርህ ይሆን? 💻", "AI ስራችንን ይወስድብናል? አይመስለኝም! 🤖",
        "ትላንት በህልሜ ኮድ ስጽፍ አደርኩ! 💤", "የኔ ምርጥ ቋንቋ Dart ነው! 🎯",
        "GitHub ላይ ኮከብ ስጠኝ! ⭐", "IT Support ማለት የሰዎችን ህይወት ማቅለል ነው! 🤝",
        "የኔ ዌብሳይት ፈጣን ነው አይደል? ⚡", "Data Science መማር ትፈልጋለህ? 📊",
        "Cyber Security በጣም ወሳኝ ነው! 🛡️", "Habtie Tesfaw - IT Professional since 2024! 🎓",
        "አሁን መቶ ሊሞላ ነው፣ አትንካኝ በቃ! 🛑", "ይህ መልዕክት ለተጠቃሚው ክብር የተጻፈ ነው! 🙏",
        "የኮምፒውተር ሳይንስ ፍቅር ነው! ❤️", "Frontend ዲዛይን ላይ ጎበዝ ነኝ! 🎨",
        "Backend ሲስተም በ Supabase የተገነባ ነው! 🗄️", "Flask የ Python ምርጥ ስጦታ ነው! 🐍",
        "Vercel Deployment አሪፍ ነው! 🚀", "ዛሬ ምን አዲስ ነገር ተማርክ? 🧠",
        "IT Professional መሆን ታላቅ ኩራት ነው! 🏅", "ለማንኛውም ሲስተም እኔን ጥራኝ! 📞",
        "የ procurement system በ PHP ሰርቼ አውቃለሁ! 🐘", "Flutter ስትጠቀም ደስ ይላል! 💙",
        "ስራህን በቴክኖሎጂ ቀይረው! 🔄", "ወደ ፊት ብዙ ስራዎች እሰራለሁ! 🔮",
        "Habtie - ሰራተኛ እና ታታሪ! 💪", "አትንኩኝ ያልኩት ለጨዋታ ነው! 😉",
        "የቴክኖሎጂ ዓለም ሰፊ ነው! 🌌", "አዳዲስ ቋንቋዎችን መማር አቁመህ ታውቃለህ? 📚",
        "ኮድ መጻፍ ማለት ችግር መፍታት ነው! 🧩", "ሲስተምህ ከዘገየ መፍትሄው እኔ ጋር ነው! ⏱️",
        "የዌብሳይትህ ደህንነት ተጠብቋል? 🔒", "Cloud Computing የወደፊት ጉዟችን ነው! ☁️",
        "Habtie - የ IT አማካሪዎ! 💼", "በቴክኖሎጂ ዓለም የሁልጊዜ ተማሪ ነኝ! 🎓",
        "IT የህይወታችን አካል ሆኗል! 🌐", "መልካም እድል ለሁላችንም! 🍀",
        "የኔ አላማ ሰዎችን መርዳት ነው! 🤝", "አሁን 100 ሆነ! በቃ አረፍ በል! 🎉",
        "Habtie - Gambella, Ethiopia! 🇪🇹"
    ];


    // --- 5. "Don't Touch" Button Logic (Card Spin & Global Alert) ---
    const injectButtons = () => {
        document.querySelectorAll('.card, .dynamic-card').forEach(card => {
            if (!card.querySelector('.dont-touch-btn')) {
                const btn = document.createElement('button');
                btn.innerHTML = "Don't Touch 🚫";
                btn.className = "dont-touch-btn";

                // ካርዱ የ Overlay መነሻ እንዲሆን
                card.style.position = "relative";

                btn.onclick = (e) => {
                    // የካርዱን ሊንክ እንዳይከፍት መከልከል
                    e.stopPropagation();

                    // 1. ካርዱ እንዲዞር ማድረግ (ልክ እንደ ፎቶው)
                    card.classList.add('spin-active');

                    // 2. በዘፈቀደ አንድ መልዕክት መምረጥ
                    const randomMsg = messages[Math.floor(Math.random() * messages.length)];

                    // 3. መልዕክቱን በዛ በሚያምረው Alert Dialog ማሳየት
                    if (window.showAlert) {
                        window.showAlert(randomMsg);
                    }

                    // 4. አኒሜሽኑ ሲያልቅ Spin ክላሱን ማንሳት (ለቀጣይ ዝግጁ እንዲሆን)
                    setTimeout(() => {
                        card.classList.remove('spin-active');
                    }, 1000);
                };
                card.appendChild(btn);
            }
        });
    };
    injectButtons();
    // --- 6. Hero Photo Spin ---
    const heroImg = document.querySelector('.hero-img');

    if (heroImg) {
        const funnyMessages = [
            "አይዞህ! 360 ዲግሪ መዞር እችላለሁ! 🌀",
            "ዋው! በደንብ አዞርከኝ እኮ! 😵‍ስ",
            "እስቲ ደግመህ ንካኝ! 🔄",
            "አይዞህ ሀብቴ ነኝ፣ አልወድቅም! 😎",
            "መዞር ይመቸኛል! 🎡",
            // አዳዲስ የተጨመሩ (30 ጥቅሶች)
            "ኮዲንግ እና እኔ አንለያይም! 💻",
            "ይሄ ዌብሳይት በ Flutter ቢሆን ኖሮስ? 🤔",
            "ባህረ ሃሳብን እናስላ ቢባል ምን ትላለህ? 📅",
            "ሲስተሙ መስራቱን አረጋግጠሃል? ✅",
            "አንዳንዴ መዞር ለጤና ጥሩ ነው! 🏃‍♂️",
            "ባክህ አታዞረኝ ጭንቅላቴ ውስጥ ኮድ አለ! 🧠",
            "ሀብቴ እባላለሁ፣ የሶፍትዌር ጠቢብ! 🛠️",
            "ድካም አላውቅም፣ እኔ AI ነኝ! 🤖",
            "ይሄን ዌብሳይት ስለጎበኘህ ደስ ብሎኛል! 😊",
            "ካንተ ጋር መስራት ደስ ይላል! 🤝",
            "ፕሮጀክቶቼን አይተሃል? 📁",
            "ስራ ካለህ እኔ ዝግጁ ነኝ! 💼",
            "ቡና ጠጥተሃል ወይስ በባዶ ሆድህ ነው የምታዞረኝ? ☕",
            "ስህተት (Bug) የለም፣ ሁሉም 'Feature' ነው! 🐞",
            "በሰከንድ ሺህ መስመር ኮድ እጽፋለሁ! ⚡",
            "UI/UX ዲዛይኑ ተመችቶሃል? 🎨",
            "Supabase ዳታቤዜን ሞልቶታል! 🗄️",
            "Dart እና Flutter የልብ ጓደኞቼ ናቸው! 💙",
            "አለምን በቴክኖሎጂ እንቀይራለን! 🌍",
            "ለማንኛውም ጥያቄ እኔ ዝግጁ ነኝ! 🙋‍♂️",
            "Python በጣም ቀላል ነው አይደል? 🐍",
            "አድራሻዬን እዛው ኮንታክት ላይ ታገኘዋለህ! 📍",
            "የCV Maker አፑን ሞክረኸዋል? 📄",
            "ምስጢር ልንገርህ? እኔ በጣም ጎበዝ ነኝ! 🤫",
            "ይሄን ፎቶ መንካት ሱስ ይሆንብሃል! ✨",
            "እንኳን በሰላም መጣህ ወዳጄ! 👋",
            "ፈጣን መረጃ (Fetan Mereja) ይድረስህ! 📢",
            "አይዞህ አይዞህ! አታዞረኝ! 🛑",
            "ወደፊት ታዋቂ ዲቨሎፐር እሆናለሁ! 🌟",
            "ኮድህ 'Clean' መሆኑን አረጋግጥ! 🧼",
            "አመሰግናለሁ! ደግመህ ንካኝ! ❤️"
        ];

        heroImg.onclick = () => {
            const randomMessage = funnyMessages[Math.floor(Math.random() * funnyMessages.length)];
            heroImg.classList.add('spin-active');
            window.showAlert(randomMessage);
            setTimeout(() => heroImg.classList.remove('spin-active'), 1000);
        };
    }

    // --- 7. Improved Typewriter ---
    const tw = document.querySelector('.typewriter');
    const roles = tw ? JSON.parse(tw.getAttribute('data-text')) : ["IT Professional"];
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

    // --- 8. Auto-Greeting ---
    const hour = new Date().getHours();
    let greeting = hour < 12 ? "Good Morning!" : hour < 18 ? "Good Afternoon!" : "Good Evening!";
    console.log(`${greeting} Welcome to Habtie Tesfaw's Portfolio!`);
    window.addEventListener('click', (e) => {
        const modal = document.getElementById('cv-popup');
        if (e.target == modal) modal.style.display = "none";
    });

});