(()=>{const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const toast=m=>{const t=$('#toast');t.textContent=m;t.style.opacity=1;setTimeout(()=>t.style.opacity=0,2000)};
const root=document.documentElement;if(localStorage.getItem('fs-theme')==='light')root.classList.remove('dark');
$('#theme').onclick=()=>{root.classList.toggle('dark');localStorage.setItem('fs-theme',root.classList.contains('dark')?'dark':'light')};
$('#menu').onclick=()=>$('#mnav').classList.toggle('hidden');
/* search */
let idx=null;$('#sbtn').onclick=async()=>{$('#smodal').classList.remove('hidden');$('#sin').focus();if(!idx)idx=await fetch('/assets/search.json').then(r=>r.json()).catch(()=>[])};
$('#sclose').onclick=()=>$('#smodal').classList.add('hidden');
$('#sin').oninput=e=>{const q=e.target.value.toLowerCase();$('#sres').innerHTML=q?(idx||[]).filter(x=>(x[0]+x[2]).toLowerCase().includes(q)).slice(0,12).map(x=>`<li><a class="underline" href="${x[1]}">${x[0]}</a> <small>${x[2]}</small></li>`).join('')||'<li>No results</li>':''};
/* slider */
const sl=$$('.slide');if(sl.length){let i=0,t;const go=n=>{sl[i].classList.add('opacity-0','pointer-events-none');i=(n+sl.length)%sl.length;sl[i].classList.remove('opacity-0','pointer-events-none')},au=()=>{clearInterval(t);t=setInterval(()=>go(i+1),5000)};$('#sp').onclick=()=>{go(i-1);au()};$('#sn').onclick=()=>{go(i+1);au()};au()}
/* share */
const S={Facebook:u=>'https://www.facebook.com/sharer/sharer.php?u='+u,X:(u,t)=>`https://twitter.com/intent/tweet?url=${u}&text=${t}`,WhatsApp:(u,t)=>'https://wa.me/?text='+t+'%20'+u,Telegram:(u,t)=>`https://t.me/share/url?url=${u}&text=${t}`,Reddit:(u,t)=>`https://reddit.com/submit?url=${u}&title=${t}`};
$$('[data-sh]').forEach(a=>a.addEventListener('click',()=>{a.href=S[a.dataset.sh](encodeURIComponent(location.href),encodeURIComponent(document.title))}));
const cp=$('#copy');if(cp)cp.onclick=()=>navigator.clipboard.writeText(location.href).then(()=>toast('Link copied'),()=>toast('Copy failed'));
/* text to speech */
const syn=window.speechSynthesis;let ch=[],ci=0,pl=false;
function speak(){if(!syn)return toast('Speech is not supported in this browser');if(ci>=ch.length)return stop();const u=new SpeechSynthesisUtterance(ch[ci]);u.lang='en-US';u.rate=+$('#rate').value;u.onend=()=>{if(pl){ci++;$('#pbar').style.width=(ci/ch.length*100)+'%';$('#ppct').textContent=Math.round(ci/ch.length*100)+'%';speak()}};syn.speak(u)}
function stop(){pl=false;syn&&syn.cancel();$('#player').classList.add('hidden');$('#pbar').style.width=0;$('#ppct').textContent='0%'}
const ls=$('#listen');if(ls){ls.onclick=()=>{syn&&syn.cancel();ch=(($('#rtitle').textContent+'. '+$('#rbody').innerText).match(/[^.!?]+[.!?]*/g)||[]).map(s=>s.trim()).filter(Boolean);ci=0;pl=true;$('#player').classList.remove('hidden');$('#pp').textContent='Pause';speak()};
$('#ps').onclick=stop;$('#pp').onclick=()=>{if(pl){pl=false;syn.cancel();$('#pp').textContent='Play'}else{pl=true;$('#pp').textContent='Pause';speak()}};$('#rate').onchange=()=>{if(pl){syn.cancel();speak()}};addEventListener('pagehide',()=>syn&&syn.cancel())}
/* translate */
window.googleTranslateElementInit=()=>new google.translate.TranslateElement({pageLanguage:'en',autoDisplay:false},'google_translate_element');
const g=document.createElement('script');g.src='https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';document.head.appendChild(g);
$('#lang').onchange=e=>{const c=$('.goog-te-combo');if(!c)return toast('Translator is still loading');c.value=e.target.value;c.dispatchEvent(new Event('change'))};
/* forms */
const cf=$('#cform');if(cf)cf.onsubmit=e=>{e.preventDefault();const m=$('#cmsg');if(!cf.n.value.trim()||!/^\S+@\S+\.\S+$/.test(cf.e.value)||cf.m.value.trim().length<10){m.textContent='Enter your name, a valid email and a message of at least 10 characters.';m.className='text-sm text-red-500';return}m.textContent='Message sent. We will reply soon.';m.className='text-sm text-green-500';cf.reset()};
$('#nform').onsubmit=e=>{e.preventDefault();toast('Subscribed. Thank you!');e.target.reset()};
$$('.adsbygoogle').forEach(()=>{try{(window.adsbygoogle=window.adsbygoogle||[]).push({})}catch(e){}});
if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(()=>{});})();