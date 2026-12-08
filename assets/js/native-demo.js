(() => {
 const key='hivemill-demo-theme';
 const apply=theme=>{document.documentElement.dataset.theme=theme==='auto'?'':theme;document.querySelectorAll('.theme').forEach(group=>{group.dataset.current=theme;group.setAttribute('aria-label','Theme: '+theme);});document.querySelectorAll('[data-demo-theme]').forEach(a=>{const selected=a.dataset.demoTheme===theme;a.classList.toggle('on',selected);if(selected)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});};
 let theme='auto';try{theme=localStorage.getItem(key)||theme;}catch{}
 apply(theme);
 document.querySelectorAll('[data-demo-theme]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();theme=a.dataset.demoTheme;apply(theme);try{localStorage.setItem(key,theme);}catch{}}));
})();
