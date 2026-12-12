/* 確認用：宝箱を開ける演出を MP4 に録画する。ブラウザで H.264 にして tools/out/ に送り（tools/cap_server.py が受け取る）、python tools/mp4mux.py 名前 で MP4 にする
   使い方（ページの中で）：await rec(3,'chest_ur.mp4')   … 1=R 2=SR 3=UR のお宝が出るように宝箱を開けて録画する
   3D の画面（canvas）と、その上に重なる文字（SR・UR の大きな文字・光のフラッシュ・結果のカード）を合わせて録る。音は _bg.html の OfflineAudioContext で書き出して <名前>.wav にする（tools/mp4mux.py は映像だけ。音と合わせるのは Blender で）。 */
window.rec = async (rar, name, secs) => {
  const stage = document.getElementById('stage'), gl = document.getElementById('c');
  const W = stage.clientWidth, H = stage.clientHeight, K = 2, FPS = 30;
  const out = document.createElement('canvas'); out.width = (W * K) & ~1; out.height = (H * K) & ~1; const g = out.getContext('2d');
  /* 3D の画面は、描いた直後に描画の中身を直接読んで写す（画面が隠れていると、見えている絵は更新されないため） */
  const ctx = gl.getContext('webgl2') || gl.getContext('webgl'), tmp = document.createElement('canvas'), tg = tmp.getContext('2d');
  const grab = () => { const w = gl.width, h = gl.height; if (tmp.width !== w || tmp.height !== h) { tmp.width = w; tmp.height = h }
    const px = new Uint8Array(w * h * 4); ctx.readPixels(0, 0, w, h, ctx.RGBA, ctx.UNSIGNED_BYTE, px);
    const id = tg.createImageData(w, h), row = w * 4; for (let y = 0; y < h; y++) id.data.set(px.subarray((h - 1 - y) * row, (h - y) * row), y * row); tg.putImageData(id, 0, 0) };
  /* 動画の中身（H.264）だけをブラウザで作り、MP4 の箱詰めは tools/mp4mux.py でする */
  const parts = [], meta = { w: out.width, h: out.height, fps: FPS, sizes: [], keys: [], avcC: null };
  const enc = new VideoEncoder({ output: (c, m) => { const b = new Uint8Array(c.byteLength); c.copyTo(b); parts.push(b); meta.sizes.push(b.length); meta.keys.push(c.type === 'key');
      if (m?.decoderConfig?.description && !meta.avcC) meta.avcC = btoa(String.fromCharCode(...new Uint8Array(m.decoderConfig.description))) }, error: e => console.error(e) });
  enc.configure({ codec: 'avc1.42002a', width: out.width, height: out.height, bitrate: 8e6, framerate: FPS, avc: { format: 'avc' } });
  const css = (el, p) => getComputedStyle(el)[p];
  const mat = el => new DOMMatrix(css(el, 'transform') === 'none' ? undefined : css(el, 'transform'));
  const draw = () => {
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#1a0a0b'; g.fillRect(0, 0, out.width, out.height);
    const r = gl.getBoundingClientRect(), s = stage.getBoundingClientRect();
    g.drawImage(tmp, (r.left - s.left) * K, (r.top - s.top) * K, r.width * K, r.height * K);
    const fx = document.getElementById('rareFx');
    if (!fx.hidden) {
      const ur = fx.classList.contains('ur'), fl = fx.querySelector('.flash'), b = fx.querySelector('.badge'), sb = fx.querySelector('.sub');
      const fo = +css(fl, 'opacity'); if (fo > 0) { const gr = g.createRadialGradient(W * K / 2, H * K * .55, 0, W * K / 2, H * K * .55, Math.max(W, H) * K * .75);
        gr.addColorStop(0, `rgba(255,255,255,${fo})`); gr.addColorStop(.47, `rgba(255,255,255,${fo * .53})`); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, out.width, out.height) }
      const bo = +css(b, 'opacity');
      if (bo > 0) { const m = mat(b); g.save(); g.globalAlpha = bo; g.translate(W * K / 2 + m.e * K, H * K / 2 + m.f * K); g.scale(m.a, m.d);
        g.font = `900 ${96 * K}px Cinzel, serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
        if (ur) { const t = performance.now() / 1200, gr = g.createLinearGradient(-110 * K, 0, 110 * K, 0);
          ['#ff5a7a', '#ffd34a', '#6dff9a', '#5ac8ff', '#c77dff', '#ff5a7a'].forEach((c, i) => gr.addColorStop(((i / 5) + t) % 1, c));
          g.shadowColor = '#c77dff'; g.shadowBlur = 30 * K; g.fillStyle = '#3a1a5a'; g.fillText(b.textContent, 0, 3 * K); g.fillStyle = gr; g.fillText(b.textContent, 0, 0) }
        else { g.fillStyle = '#7a4a00'; g.fillText(b.textContent, 0, 4 * K); for (const [c, bl] of [['#ff9d1a', 40], ['#ffcf4a', 18], ['#fff', 6]]) { g.shadowColor = c; g.shadowBlur = bl * K; g.fillStyle = '#fff6d8'; g.fillText(b.textContent, 0, 0) } }
        g.restore() }
      const so = +css(sb, 'opacity');
      if (so > 0) { const m = mat(sb); g.save(); g.globalAlpha = so; g.font = `700 ${14 * K}px Cinzel, serif`; g.textAlign = 'center'; g.letterSpacing = 4 * K + 'px';
        g.shadowColor = ur ? '#c77dff' : '#ffb43a'; g.shadowBlur = 10 * K; g.fillStyle = ur ? '#f3e2ff' : '#ffe9a8'; g.fillText(sb.textContent, W * K / 2, (H / 2 + 66) * K + m.f * K); g.restore() }
    }
    const rv = document.getElementById('reveal');
    if (!rv.hidden) { const q = rv.getBoundingClientRect(), x = (q.left - s.left) * K, y = (q.top - s.top) * K, w = q.width * K, h = q.height * K;
      g.save(); g.globalAlpha = +css(rv, 'opacity'); g.fillStyle = 'rgba(18,7,8,.85)'; g.strokeStyle = 'rgba(232,177,74,.5)'; g.lineWidth = K;
      g.beginPath(); g.roundRect(x, y, w, h, 16 * K); g.fill(); g.stroke(); g.textAlign = 'center';
      for (const el of rv.querySelectorAll('.new,h3,.stars,#rvDesc,button')) { if (el.hidden) continue; const e = el.getBoundingClientRect(), cs = getComputedStyle(el);
        if (el.tagName === 'BUTTON') { g.fillStyle = el.classList.contains('gold') ? '#d9a441' : '#2a1416'; g.beginPath(); g.roundRect((e.left - s.left) * K, (e.top - s.top) * K, e.width * K, e.height * K, 10 * K); g.fill() }
        g.fillStyle = el.tagName === 'BUTTON' && el.classList.contains('gold') ? '#1a0a0b' : cs.color; g.font = `${cs.fontWeight} ${parseFloat(cs.fontSize) * K}px ${cs.fontFamily}`; g.textBaseline = 'middle';
        const lines = el.id === 'rvDesc' ? wrap(g, el.textContent, (e.width - 8) * K) : [el.textContent], lh = parseFloat(cs.fontSize) * 1.45 * K;
        lines.forEach((l, i) => g.fillText(l, (e.left - s.left + e.width / 2) * K, (e.top - s.top) * K + lh / 2 + i * lh)) }
      g.restore() }
    const cf = document.getElementById('confetti');
    if (cf && !cf.hidden && cf.width) g.drawImage(cf, 0, 0, out.width, out.height);
  };
  const wrap = (g, t, w) => { const o = []; let l = ''; for (const ch of t) { if (g.measureText(l + ch).width > w) { o.push(l); l = ch } else l += ch } l && o.push(l); return o };
  /* 時計を止めて、1コマずつ進めながら写す（画面が隠れていても速さが正しくなる） */
  const RP = performance.now.bind(performance), RST = window.setTimeout, RSI = window.setInterval, RRAF = window.requestAnimationFrame;
  /* 音：録画用ページ（_bg.html）では AudioContext を、あとでまとめて書き出せる OfflineAudioContext に置きかえてある */
  if ('__RecAC' in window && window.Snd) Snd.unlock(); const AUD = !!window.__RecAC;
  let VT = RP(), raf = []; const q = [], AS = new Map();
  performance.now = () => VT;
  window.requestAnimationFrame = cb => { raf.push(cb); return raf.length };
  window.setTimeout = (f, ms = 0, ...x) => { q.push({ t: VT + (+ms || 0), f, x }); return q.length };
  window.setInterval = (f, ms = 0, ...x) => { q.push({ t: VT + (+ms || 0), f, x, every: Math.max(1, +ms || 0) }); return q.length };
  for (let i = 0; i < 400 && !raf.length; i++) await new Promise(r => RST(r, 10));   /* 動いているループの次の1コマをつかまえる */
  if (!raf.length) { performance.now = RP; window.setTimeout = RST; window.requestAnimationFrame = RRAF; throw new Error('描画ループをつかまえられなかった') }
  if (AUD) { window.__AT0 = VT; window.__ARec = true }   /* 音の時刻 0 ＝ 動画の最初のコマ */
  const R = Math.random, x = { 3: .005, 2: .03, 1: .5 }[rar]; let n = 0; Math.random = () => (n++ === 0 ? x : R());
  document.getElementById('openBtn').click(); Math.random = R;
  for (const [ms, f] of (window.REC_PLAN || [])) q.push({ t: VT + ms, f, x: [] });   /* 録画中に押すボタンなど（[時刻ms, 関数]） */
  const N = Math.round((secs || ({ 3: 7.6, 2: 6.6, 1: 5.4 }[rar])) * FPS);
  for (let i = 0; i < N; i++) {
    VT += 1000 / FPS;
    for (const e of q.filter(e => e.t <= VT && !e.done)) { if (e.every) { while (e.t <= VT) { e.f(...e.x); e.t += e.every } } else { e.done = true; e.f(...e.x) } }
    for (const an of document.getAnimations()) { const key = an.effect?.target; let m = AS.get(key); if (!m) AS.set(key, m = {});
      const nm = an.animationName || an.id || 'a'; if (m[nm] === undefined) m[nm] = VT; an.pause(); an.currentTime = VT - m[nm] }
    for (const [el, m] of AS) if (!el || el.closest('[hidden]')) AS.delete(el);   /* 隠れたら次に出るとき最初から */
    const cbs = raf; raf = []; for (const cb of cbs) cb(VT); grab();
    draw();
    if (window.REC_DBG && i % 20 === 0) { const b = await new Promise(r => out.toBlob(r)); await fetch('http://127.0.0.1:8766/save?n=dbg_' + String(i).padStart(3, '0') + '.png', { method: 'POST', body: b, mode: 'no-cors' }) }
    if (window.REC_DBG && i % 10 === 0) { const fx = document.getElementById('rareFx'), bb = fx.querySelector('.badge'); (window.REC_LOG = window.REC_LOG || []).push([i, fx.hidden, fx.className, getComputedStyle(bb).opacity, q.filter(e => !e.done).length]) }
    const fr = new VideoFrame(out, { timestamp: Math.round(i * 1e6 / FPS), duration: Math.round(1e6 / FPS) });
    enc.encode(fr, { keyFrame: i % 60 === 0 }); fr.close();
    if (enc.encodeQueueSize > 8) await new Promise(r => RST(r, 5));
  }
  await enc.flush();
  window.__ARec = false;
  performance.now = RP; window.setTimeout = RST; window.setInterval = RSI; window.requestAnimationFrame = RRAF; for (const e of q) if (!e.done && !e.every) RST(e.f, Math.max(0, e.t - VT), ...e.x);
  for (const cb of raf) RRAF(cb);
  const blob = new Blob(parts), base = name.replace(/\.mp4$/, '');
  if (AUD) {   /* 鳴らした音を書き出して WAV で送る（長さは動画と同じ） */
    const buf = await window.__RecAC.startRendering(), sr = buf.sampleRate, n = Math.min(buf.length, Math.round(N / FPS * sr)), ch = buf.numberOfChannels;
    const dv = new DataView(new ArrayBuffer(44 + n * ch * 2)), w = (o, t) => [...t].forEach((c, i) => dv.setUint8(o + i, c.charCodeAt(0)));
    w(0, 'RIFF'); dv.setUint32(4, 36 + n * ch * 2, true); w(8, 'WAVEfmt '); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, ch, true);
    dv.setUint32(24, sr, true); dv.setUint32(28, sr * ch * 2, true); dv.setUint16(32, ch * 2, true); dv.setUint16(34, 16, true); w(36, 'data'); dv.setUint32(40, n * ch * 2, true);
    const cd = [...Array(ch)].map((_, c) => buf.getChannelData(c));
    for (let i = 0, o = 44; i < n; i++) for (let c = 0; c < ch; c++, o += 2) dv.setInt16(o, Math.max(-1, Math.min(1, cd[c][i])) * 32767, true);
    await fetch('http://127.0.0.1:8766/save?n=' + encodeURIComponent(base + '.wav'), { method: 'POST', body: new Blob([dv.buffer]), mode: 'no-cors' });
  }
  await fetch('http://127.0.0.1:8766/save?n=' + encodeURIComponent(base + '.h264'), { method: 'POST', body: blob, mode: 'no-cors' });
  await fetch('http://127.0.0.1:8766/save?n=' + encodeURIComponent(base + '.json'), { method: 'POST', body: JSON.stringify(meta), mode: 'no-cors' });
  return [name, blob.size, N, !!meta.avcC];
};
/* 録った MP4 から、決まった時刻のコマを PNG にして tools/out/ に保存する（確認用） */
window.frames2 = async (name, times) => {
  const v = document.createElement('video'); v.muted = true; v.src = '/tools/out/' + name + '?' + Date.now(); await new Promise((r, j) => { v.onloadeddata = r; v.onerror = () => j(v.error && v.error.message) });
  const c = document.createElement('canvas'); c.width = v.videoWidth; c.height = v.videoHeight; const g = c.getContext('2d');
  for (const t of times) { v.currentTime = t; await new Promise(r => v.onseeked = r); g.drawImage(v, 0, 0); const b = await new Promise(r => c.toBlob(r));
    await fetch('http://127.0.0.1:8766/save?n=' + name.replace('.mp4', '') + '_f' + String(Math.round(t * 10)).padStart(3, '0') + '.png', { method: 'POST', body: b, mode: 'no-cors' }) }
  return [v.duration, c.width, c.height];
};
