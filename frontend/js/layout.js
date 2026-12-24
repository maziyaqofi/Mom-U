const navItems=[
    ['dashboard.html','⌂','Dashboard'],
    ['medication.html','✚','Medication Information'],
    ['medical.html','▤','Medical Information'],
    ['consultation.html','☏','Consultation'],
    ['pregnancy.html','▦','Pregnancy Journey'],
    ['personalization.html','♙','Personalization'],
    ['nutrition.html','♧','Nutrition & Food']
];

const current=location.pathname.split('/').pop()||'index.html';
const active=current==='index.html'?'dashboard.html':current;
const navLink=([href,ico,label])=>`<a href="${href}" class="${active===href?'active':''}"><span class="ico">${ico}</span><span>${label}</span></a>`;
document.getElementById('app-shell').innerHTML=`

<aside class="sidebar">
<a class="brand" href="dashboard.html">
    <span>
        <strong>MOM-U</strong>
        <small>Maternal Companion</small>
    </span>
</a>

 <div class="profile">
    <div class="avatar">KL</div>
    <div>
        <strong>Kitty Ley</strong>
        <small>kittyley@gmail.com</small>
    </div>
    </div>
    
    <nav class="nav">${navItems.map(navLink).join('')}
        
        <a href="settings.html">
            <span class="ico">⚙</span>
            <span>Settings</span>
        </a>
    
    <div class="sidebar-bottom nav"><a href="index.html"><span class="ico">⇥</span><span>Log Out</span></a></div>
</aside>
<div class="main">

<header class="topbar">
    <label class="global-search">⌕ <input id="global-search" placeholder="Search anything here..." />
    </label>
    <div class="top-actions">
        <button class="icon-btn notification-btn"
                aria-label="Notifications"
                title="Notifications">
            <svg
                width="23"
                height="23"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.7"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true">
                <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/>
                <path d="M10 21h4"/>
            </svg>
            <i class="dot"></i>
        </button>
    </div>
</header>

 <main class="content" id="page-content"></main>
</div>`;
const search=document.getElementById('global-search');
search?.addEventListener('keydown',e=>{if(e.key==='Enter'&&search.value.trim()){location.href='medical.html?q='+encodeURIComponent(search.value.trim())}});
