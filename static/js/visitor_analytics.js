// 1. የቪዚተሩን መረጃ መሰብሰብ
async function trackVisitor() {
    const visitorData = {
        device_platform: navigator.userAgentData ? navigator.userAgentData.platform : navigator.platform,
        screen_resolution: `${window.screen.width}x${window.screen.height}`,
        browser_language: navigator.language,
        referrer_url: document.referrer || 'Direct',
        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone, visitor_id: localStorage.getItem('visitor_id') || 'visitor_' + Math.random().toString(36).substr(2, 9),
        created_at: new Date().toISOString()
    };

    // visitor_id ለሚቀጥለው ጊዜ እንዲቀመጥ
    if (!localStorage.getItem('visitor_id')) {
        localStorage.setItem('visitor_id', visitorData.visitor_id);
    }

    try {
        // 2. ዳታውን ወደ Supabase መላክ (የአንተን supabase URL እና Key መጠቀምህን አረጋግጥ)
        const { data, error } = await supabase
            .from('visitor_insights')
            .insert([visitorData]);

        if (error) {
            console.error('Tracking Error:', error.message);
        } else {
            console.log('Visitor tracked successfully!');
        }
    } catch (err) {
        console.error('Unexpected tracking error:', err);
    }
}

// ገጹ ተጭኖ ሲያልቅ መመዝገብ ይጀምር
document.addEventListener('DOMContentLoaded', trackVisitor);