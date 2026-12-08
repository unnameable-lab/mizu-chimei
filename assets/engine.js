// 色地名の地図シリーズ 共通の地図エンジン（canvas、外部ライブラリなし）
window.IRO = (function () {
  const COLS = {白:'#f6f3ec',黒:'#141414',赤:'#d7262e',青:'#2463c4',緑:'#2f9a44',紫:'#7d3fa3',金:'#d9a51c',銀:'#b9bec5',黄:'#f2d400',紅:'#e2245f',朱:'#f0602c',茶:'#7b4a26',藍:'#1f3477',碧:'#21918d',翠:'#45b86f',丹:'#c9462d',灰:'#8c8c8c',紺:'#1d2a57',茜:'#b0263a',蒼:'#4479a0',玄:'#2c2420',橙:'#f08c1c',桃:'#f39cb8'};
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const K = Math.cos(36 * Math.PI / 180);
  const JUMP = {all:[127.5,26,146,45.6], tokyo:[139.55,35.55,139.95,35.82], osaka:[135.35,34.55,135.7,34.8], kyushu:[129.5,31,132.2,34], tohoku:[139.5,37.5,142.2,41.6]};

  function create(o) {
    const fig = o.el, cv = document.createElement('canvas'), ctx = cv.getContext('2d');
    fig.prepend(cv);
    const tip = fig.querySelector('.tip');
    let LAND = [], bg = null, pts = o.points || [], filt = () => true, sel = null, shown = [];
    const view = {cx:137.5, cy:37.6, s:40};
    function size() { const r = fig.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = r.width * d; cv.height = r.height * d; ctx.setTransform(d,0,0,d,0,0); return r; }
    const P = (lo, la, r) => [r.width/2 + (lo - view.cx) * K * view.s, r.height/2 - (la - view.cy) * view.s];
    const zf = () => Math.pow(view.s / 40, 0.4);
    function draw() {
      const r = size(); ctx.clearRect(0,0,r.width,r.height);
      ctx.fillStyle = o.landFill || '#c2c5bb'; ctx.strokeStyle = '#8f938a'; ctx.lineWidth = .6;
      for (const poly of LAND) { ctx.beginPath(); poly.forEach((p,i) => { const [x,y] = P(p[0],p[1],r); i ? ctx.lineTo(x,y) : ctx.moveTo(x,y); }); ctx.closePath(); ctx.fill(); ctx.stroke(); }
      if (bg && bg.img.complete && bg.on !== false) {
        const [x0,y0] = P(bg.b[0], bg.b[3], r), [x1,y1] = P(bg.b[2], bg.b[1], r);
        ctx.globalAlpha = bg.alpha || 1; ctx.imageSmoothingEnabled = view.s < 400; ctx.drawImage(bg.img, x0, y0, x1-x0, y1-y0); ctx.globalAlpha = 1;
      }
      shown = [];
      for (const p of pts) { if (!filt(p)) continue; const [x,y] = P(p.lon,p.lat,r); if (x<-30||y<-30||x>r.width+30||y>r.height+30) continue; shown.push({p,x,y,rr:Math.max(1.6,(o.radius ? o.radius(p) : 3) * zf())}); }
      if (o.line && (o.lineAlways || view.s > 300)) {
        ctx.lineWidth = 1;
        for (const s of shown) { const c = o.line(s.p); if (!c) continue; const [x,y] = P(c[0],c[1],r); ctx.strokeStyle = o.lineColor ? o.lineColor(s.p) : 'rgba(20,20,20,.35)'; ctx.lineWidth = o.lineWidth || 1; ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(s.x,s.y); ctx.stroke(); }
      }
      shown.sort((a,b) => (o.dim && o.dim(b.p)) - (o.dim && o.dim(a.p)) || b.rr - a.rr);
      for (const s of shown) {
        const dim = o.dim && o.dim(s.p);
        ctx.globalAlpha = dim ? .32 : .92;
        ctx.beginPath(); ctx.arc(s.x,s.y,s.rr,0,6.2832); ctx.fillStyle = o.color ? o.color(s.p) : COLS[s.p.c] || '#999'; ctx.fill();
        ctx.lineWidth = .7; ctx.strokeStyle = 'rgba(0,0,0,.5)'; ctx.stroke();
        if (o.ring && o.ring(s.p)) { ctx.globalAlpha = 1; ctx.beginPath(); ctx.arc(s.x,s.y,s.rr+2.2,0,6.2832); ctx.lineWidth = 1.8; ctx.strokeStyle = '#fff'; ctx.stroke(); }
      }
      ctx.globalAlpha = 1;
      if (sel) { const [x,y] = P(sel.lon,sel.lat,r); ctx.beginPath(); ctx.arc(x,y,9,0,6.2832); ctx.lineWidth = 2.5; ctx.strokeStyle = '#ffd400'; ctx.stroke(); }
      o.onDraw && o.onDraw(pts.filter(filt));
    }
    function fit(b) { const r = fig.getBoundingClientRect(); view.cx = (b[0]+b[2])/2; view.cy = (b[1]+b[3])/2; view.s = Math.min(r.width/((b[2]-b[0])*K), r.height/(b[3]-b[1])) * .95; draw(); }
    function zoomAt(px,py,f) { const r = fig.getBoundingClientRect(); const x = px-r.left-r.width/2, y = py-r.top-r.height/2; const lo = view.cx + x/(K*view.s), la = view.cy - y/view.s; view.s = Math.min(Math.max(view.s*f,15),40000); view.cx = lo - x/(K*view.s); view.cy = la + y/view.s; draw(); }
    function hit(e) { const r = fig.getBoundingClientRect(), x = e.clientX-r.left, y = e.clientY-r.top; let best = null, bd = 1e9; for (const s of shown) { const d = Math.hypot(s.x-x, s.y-y); if (d <= Math.max(s.rr,7) && d < bd) { bd = d; best = s; } } return best; }
    function showTip(h,e) { if (!tip) return; if (!h) { tip.style.display = 'none'; return; } const r = fig.getBoundingClientRect(); tip.innerHTML = o.tip(h.p); tip.style.display = 'block'; let x = e.clientX-r.left+14, y = e.clientY-r.top+14; if (x+270 > r.width) x -= 290; if (y+160 > r.height) y -= 180; tip.style.left = x+'px'; tip.style.top = y+'px'; }
    const ptrs = new Map(); let last = null, pinch = null;
    cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); ptrs.set(e.pointerId,[e.clientX,e.clientY]); fig.classList.add('drag'); last = [e.clientX,e.clientY]; if (ptrs.size === 2) { const [a,b] = [...ptrs.values()]; pinch = Math.hypot(a[0]-b[0],a[1]-b[1]); } });
    cv.addEventListener('pointermove', e => {
      if (ptrs.has(e.pointerId)) { ptrs.set(e.pointerId,[e.clientX,e.clientY]);
        if (ptrs.size === 2 && pinch) { const [a,b] = [...ptrs.values()]; const dd = Math.hypot(a[0]-b[0],a[1]-b[1]); zoomAt((a[0]+b[0])/2,(a[1]+b[1])/2,dd/pinch); pinch = dd; return; }
        view.cx -= (e.clientX-last[0])/(K*view.s); view.cy += (e.clientY-last[1])/view.s; last = [e.clientX,e.clientY]; if (tip) tip.style.display = 'none'; draw(); return; }
      showTip(hit(e), e); });
    const up = e => { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; if (!ptrs.size) fig.classList.remove('drag'); };
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    cv.addEventListener('wheel', e => { e.preventDefault(); zoomAt(e.clientX,e.clientY,Math.exp(-e.deltaY*.0015)); }, {passive:false});
    cv.addEventListener('dblclick', e => zoomAt(e.clientX,e.clientY,2));
    cv.addEventListener('click', e => { const h = hit(e); if (h) { sel = h.p; draw(); showTip(h,e); } });
    fig.querySelectorAll('[data-z]').forEach(b => b.onclick = () => { const r = fig.getBoundingClientRect(); zoomAt(r.left+r.width/2, r.top+r.height/2, b.dataset.z === 'in' ? 1.8 : 1/1.8); });
    fig.querySelectorAll('[data-j]').forEach(b => b.onclick = () => fit(JUMP[b.dataset.j]));
    const ro = new ResizeObserver(() => draw()); ro.observe(fig);
    if (o.bg) { bg = {img:new Image(), b:o.bg.bounds, alpha:o.bg.alpha}; bg.img.onload = () => draw(); bg.img.src = o.bg.src; }
    fetch(o.landUrl || '../../assets/land.json').then(r => r.json()).then(l => { LAND = l; fit(JUMP.all); });
    return {
      draw, fit,
      setPoints(p) { pts = p; draw(); },
      setFilter(f) { filt = f; draw(); },
      setBg(on) { if (bg) { bg.on = on; draw(); } },
      focus(p) { sel = p; const w = .06; fit([p.lon-w, p.lat-w*.7, p.lon+w, p.lat+w*.7]); }
    };
  }
  return {create, COLS, esc, BOUNDS:[122.9,24.0,146.0,45.6]};
})();
