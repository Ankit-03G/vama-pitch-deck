"""Build index.html (the deck) from src/: deck.json order, deck.css, slides/<id>.html."""
import json, re, pathlib
R = pathlib.Path(__file__).parent
d = json.loads((R/'src/deck.json').read_text())
css = (R/'src/deck.css').read_text()
slides = []
for i, sid in enumerate(d['order']):
    h = (R/f'src/slides/{sid}.html').read_text()
    h = re.sub(r'<aside>.*?</aside>', '', h, flags=re.S)
    h = h.replace('<section ', f'<section data-i="{i}" ', 1)
    sect = [x['name'] for x in d['sections'] if d['order'].index(x['start']) <= i][-1]
    n = len(d['order'])
    top = f'<div class="gridov"></div><div class="top"><div class="lock"><img src="assets/logos/od-white.png" alt="OpenDirector"><span class="x">×</span><img class="vama" src="assets/logos/vama-white.svg" alt="VAMA"></div><span class="mono meta">OpenDirector × VAMA · 08.12.2026</span></div>'
    foot = f'<div class="foot"><span class="mono num"><b>{i+1:02d}</b> / {n:02d}</span><div class="bar"><i style="width:{(i+1)/n*100:.1f}%"></i></div><span class="mono sect">{sect}</span></div><div class="grain"></div>'
    h = re.sub(r'(<section[^>]*>)', lambda m: m.group(1) + top, h, count=1)
    h = h.replace('</section>', foot + '</section>')
    slides.append(h)
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{d['title']}</title>
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&family=JetBrains+Mono:wght@500&display=swap">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;background:#000;overflow:hidden}}
#stage{{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center center}}
#stage>section{{position:absolute;inset:0;width:1920px;height:1080px;overflow:hidden;opacity:0;visibility:hidden;transition:opacity .4s ease,visibility 0s linear .4s}}
#stage>section.on{{opacity:1;visibility:visible;transition:opacity .4s ease}}
#stage>section:not(.on) *{{animation:none!important}}
{css}
#lb{{position:fixed;inset:0;z-index:200;background:rgba(0,0,0,.92);display:none;align-items:center;justify-content:center;flex-direction:column;gap:12px}}
#lb.on{{display:flex}}#lb video{{max-width:92vw;max-height:86vh;border-radius:12px;background:#000}}
#lb .x{{font:12px 'JetBrains Mono',monospace;color:#888;letter-spacing:.08em}}
.hint{{position:fixed;right:14px;bottom:10px;font:12px 'JetBrains Mono',monospace;color:#555;z-index:99;letter-spacing:.06em}}
</style></head><body>
<div id="stage">
{chr(10).join(slides)}
</div>
<div id="lb"><video controls playsinline></video><span class="x">Esc / click outside to close</span></div>
<div class="hint">← → · F fullscreen</div>
<script>
(()=>{{
  const st=document.getElementById('stage'), ss=[...st.children];
  const fit=()=>{{const k=Math.min(innerWidth/1920,innerHeight/1080); st.style.transform=`translate(-50%,-50%) scale(${{k}})`;}};
  addEventListener('resize',fit); fit();
  let cur=-1;
  const go=n=>{{n=Math.max(0,Math.min(ss.length-1,n)); if(n===cur) return; if(cur>=0) ss[cur].classList.remove('on'); cur=n; ss[n].classList.add('on');
    history.replaceState(null,'','#'+(n+1));
    document.querySelectorAll('#stage video').forEach(v=>{{ if(!ss[n].contains(v)) v.pause(); }});
    ss[n].querySelectorAll('video[data-src]').forEach(v=>{{ if(!v.src) v.src=v.dataset.src; v.muted=true; v.play().catch(()=>{{}}); }});}};
  go((parseInt(location.hash.slice(1))||1)-1);
  addEventListener('keydown',e=>{{const k=e.key;
    if(lb.classList.contains('on')){{ if(k==='Escape') closeLB(); return; }}
    if(['ArrowRight','PageDown','Enter',' '].includes(k)){{e.preventDefault();go(cur+1);}}
    else if(['ArrowLeft','PageUp','Backspace'].includes(k)){{e.preventDefault();go(cur-1);}}
    else if(k==='Home')go(0); else if(k==='End')go(ss.length-1);
    else if(k==='f'||k==='F'){{document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen().catch(()=>{{}});}}
  }});
  const lb=document.getElementById('lb'), lbv=lb.querySelector('video');
  const closeLB=()=>{{ lbv.pause(); lbv.removeAttribute('src'); lbv.load(); lb.classList.remove('on'); }};
  addEventListener('click',e=>{{ if(e.target.closest('a')) return;
    if(lb.classList.contains('on')){{ if(!e.target.closest('#lb video')) closeLB(); return; }}
    const vc=e.target.closest('.vc'); if(vc){{ const v=vc.querySelector('video'); v.pause(); lbv.src=v.dataset.src; lbv.muted=false; lb.classList.add('on'); lbv.play().catch(()=>{{}}); return; }} go(e.clientX>innerWidth*0.3?cur+1:cur-1); }});
  let tx=null; addEventListener('touchstart',e=>tx=e.touches[0].clientX,{{passive:true}});
  addEventListener('touchend',e=>{{ if(tx===null) return; const dx=e.changedTouches[0].clientX-tx; if(Math.abs(dx)>40) go(cur+(dx<0?1:-1)); tx=null; }});
}})();
</script>
</body></html>
'''
(R/'index.html').write_text(page)
print('built', len(slides), 'slides')
