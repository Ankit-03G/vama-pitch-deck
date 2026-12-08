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
    slides.append(h)
LOGO = 'https://media.surgegrowth.io/m/org_32BUsbSNVqeiB0GM4mfw7arReAV/d9150a05cf4f4fd0a744f84ed4ca0268/preread-od-logo.png'
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{d['title']}</title>
<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300..700&family=Inter:wght@400;600&display=swap">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{height:100%;background:#0A0B09;overflow:hidden}}
#stage{{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center center}}
#stage>section{{position:absolute;inset:0;width:1920px;height:1080px;overflow:hidden;opacity:0;visibility:hidden;transition:opacity .4s ease,visibility 0s linear .4s}}
#stage>section.on{{opacity:1;visibility:visible;transition:opacity .4s ease}}
#stage>section:not(.on) *{{animation:none!important}}
{css}
.odlogo{{position:absolute;right:128px;top:116px;height:44px;width:auto}}
.foot{{position:fixed;left:0;right:0;bottom:0;height:4px;background:rgba(255,255,255,.08);z-index:9}}
.foot i{{display:block;height:100%;background:#C8F031;transition:width .3s}}
.pgnum{{position:fixed;right:18px;bottom:12px;font:600 13px Inter,Arial,sans-serif;color:#8A8F84;z-index:9;letter-spacing:.06em}}
.hint{{position:fixed;left:18px;bottom:12px;font:13px Inter,Arial,sans-serif;color:#6B7066;z-index:9}}
</style></head><body>
<div id="stage">
{chr(10).join(slides)}
</div>
<div class="foot"><i id="bar"></i></div><div class="pgnum" id="num"></div><div class="hint">← → to move · F fullscreen</div>
<script>
(()=>{{
  const st=document.getElementById('stage'), ss=[...st.children], bar=document.getElementById('bar'), num=document.getElementById('num');
  const cov=ss[0]; const lg=document.createElement('img'); lg.src='{LOGO}'; lg.alt='OpenDirector'; lg.className='odlogo'; cov.appendChild(lg);
  const fit=()=>{{const k=Math.min(innerWidth/1920,innerHeight/1080); st.style.transform=`translate(-50%,-50%) scale(${{k}})`;}};
  addEventListener('resize',fit); fit();
  let cur=-1;
  const go=n=>{{n=Math.max(0,Math.min(ss.length-1,n)); if(n===cur) return; if(cur>=0) ss[cur].classList.remove('on'); cur=n; ss[n].classList.add('on');
    bar.style.width=((n+1)/ss.length*100)+'%'; num.textContent=(n+1)+' / '+ss.length; history.replaceState(null,'','#'+(n+1));}};
  go((parseInt(location.hash.slice(1))||1)-1);
  addEventListener('keydown',e=>{{const k=e.key;
    if(['ArrowRight','PageDown','Enter',' '].includes(k)){{e.preventDefault();go(cur+1);}}
    else if(['ArrowLeft','PageUp','Backspace'].includes(k)){{e.preventDefault();go(cur-1);}}
    else if(k==='Home')go(0); else if(k==='End')go(ss.length-1);
    else if(k==='f'||k==='F'){{document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen().catch(()=>{{}});}}
  }});
  addEventListener('click',e=>{{ if(e.target.closest('a')) return; go(e.clientX>innerWidth*0.3?cur+1:cur-1); }});
  let tx=null; addEventListener('touchstart',e=>tx=e.touches[0].clientX,{{passive:true}});
  addEventListener('touchend',e=>{{ if(tx===null) return; const dx=e.changedTouches[0].clientX-tx; if(Math.abs(dx)>40) go(cur+(dx<0?1:-1)); tx=null; }});
}})();
</script>
</body></html>
'''
(R/'index.html').write_text(page)
print('built', len(slides), 'slides')
