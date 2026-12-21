/* ============================================================
   今日一格 · app.js
   纯前端 · 本地可运行 · 断网可用（AI 总结可降级）
   ============================================================ */

var LS = {
  history: 'jinyige_history_v1',   // [{id,time}] 点击记录
  fav:     'jinyige_fav_v1',       // [id] 收藏
  done:    'jinyige_done_v1',      // [id] 做过
  api:     'jinyige_api_v1',       // AI 接口地址
  theme:   'jinyige_theme_v2',
  recent:  'jinyige_recent_v1'     // 最近抽过的 id（去重窗口）
};

var state = { channel:'all', current:null, page:'explore' };
var ALL = (typeof EXPLORATIONS !== 'undefined' && EXPLORATIONS.items) ? EXPLORATIONS.items : [];
var CHANNELS = (typeof EXPLORATIONS !== 'undefined' && EXPLORATIONS.channels) ? EXPLORATIONS.channels : [];

/* ---------- 工具 ---------- */
function $(id){ return document.getElementById(id); }
function load(k, def){ try{ var v=localStorage.getItem(k); return v?JSON.parse(v):def; }catch(e){ return def; } }
function save(k,v){ try{ localStorage.setItem(k,JSON.stringify(v)); }catch(e){} }
function todayKey(){ var d=new Date(); return d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate(); }
function fmtTime(ts){ var d=new Date(ts); return (d.getMonth()+1)+'月'+d.getDate()+'日 '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0'); }
function toast(msg){ var t=$('toast'); t.textContent=msg; t.style.display='block'; clearTimeout(t._t); t._t=setTimeout(function(){t.style.display='none';},1800); }
function byId(id){ for(var i=0;i<ALL.length;i++) if(ALL[i].id===id) return ALL[i]; return null; }

/* ---------- 随机抽取：去重窗口 + 标签频道过滤 ---------- */
function channelByKey(key){
  for(var i=0;i<CHANNELS.length;i++) if(CHANNELS[i].key===key) return CHANNELS[i];
  return CHANNELS[0]||{key:'all',name:'随便逛逛',hint:'今天不做选择，让随机替你决定'};
}
function poolFor(key){
  if(!key||key==='all') return ALL.slice();
  var ch=channelByKey(key), tags=ch.tags||[];
  return ALL.filter(function(it){
    return (it.profileTags||[]).some(function(t){ return tags.indexOf(t)>-1; });
  });
}
function weightedPick(pool, recent){
  var use=pool.filter(function(it){ return recent.indexOf(it.id)<0; });
  var isFresh=use.length>0;
  if(!isFresh) use=pool.slice();                // 全抽过则重新进入轮转
  var weights=use.map(function(it){
    var w=Number(it.freq)||2;
    if(!isFresh) w=Math.max(1,w*0.35);          // 重置轮转时降低刚抽过的权重
    return w;
  });
  var total=weights.reduce(function(a,b){return a+b;},0);
  var r=Math.random()*total;
  for(var i=0;i<use.length;i++){
    r-=weights[i];
    if(r<=0) return use[i];
  }
  return use[use.length-1];
}
function pickRandom(){
  var pool = poolFor(state.channel);
  if(!pool.length){ toast('这个频道暂时没有内容'); return null; }
  var recent = load(LS.recent, []);            // 最近抽过的 id
  var item = weightedPick(pool, recent);
  recent.push(item.id);
  if(recent.length>40) recent=recent.slice(-40); // 去重窗口大小 40
  save(LS.recent,recent);
  return item;
}
/* 频道：一行胶囊，固定顺序。第一个「无所事事」含全部卡，后面为目的导向频道 */
function renderChannels(){
  var box=$('channel-list'); if(!box) return;
  box.innerHTML='';
  CHANNELS.forEach(function(ch){
    var b=document.createElement('button');
    b.className='ch-pill'+(ch.key===state.channel?' active':'')+(ch.key==='all'?' all':'');
    b.dataset.ch=ch.key;
    b.innerHTML='<span class="ch-pill-ico">'+esc(ch.icon)+'</span><span class="ch-pill-name">'+esc(ch.name)+'</span>';
    b.onclick=function(){ setChannel(ch.key); };
    box.appendChild(b);
  });
  var n=poolFor(state.channel).length;
  var ch=channelByKey(state.channel);
  $('channel-count').textContent=ch.name+' · '+n+' 张';
  $('channel-hint').textContent=ch.hint;
}
function setChannel(key){
  state.channel=key;
  renderChannels();
  $('card-placeholder').style.display='flex'; $('draw-card').style.display='none'; state.current=null;
}

/* ---------- 渲染探索页 ---------- */
function showCard(item, refresh){
  state.current = item;
  $('card-placeholder').style.display='none';
  var c=$('draw-card'); c.style.display='flex';
  c.classList.remove('refresh'); void c.offsetWidth; if(refresh) c.classList.add('refresh');
  $('card-no').textContent='NO. '+item.id.replace('E','');
  $('hero-index').textContent='NO. '+item.id.replace('E','');
  $('card-cat').textContent=item.category;
  $('card-time').textContent='⏱ '+item.duration;
  $('card-title').textContent=item.title;
  $('card-summary').textContent=item.summary;
  $('card-threshold').textContent=item.threshold;
  var tags=$('card-tags'); tags.innerHTML='';
  var topTags=(item.profileTags||item.tags||[]).slice(0,4);
  topTags.forEach(function(t,idx){ var s=document.createElement('span'); s.className=idx===0?'tag-lead':''; s.textContent='#'+t; tags.appendChild(s); });
  updateFavBtn();
}
function doDraw(){
  var item=pickRandom(); if(!item) return;
  showCard(item, $('draw-card').style.display!=='none');
  // 记录点击
  var h=load(LS.history,[]);
  h.unshift({id:item.id, time:Date.now()});
  if(h.length>500) h=h.slice(0,500);
  save(LS.history,h);
  renderStats(); renderRecent();
}
function renderStats(){
  var h=load(LS.history,[]), f=load(LS.fav,[]), d=load(LS.done,[]);
  $('stat-today').textContent=h.filter(function(x){ return todayKey()===new Date(x.time).getFullYear()+'-'+(new Date(x.time).getMonth()+1)+'-'+new Date(x.time).getDate(); }).length;
  $('stat-total').textContent=h.length;
  $('stat-fav').textContent=f.length;
  $('stat-done').textContent=d.length;
}
function renderRecent(){
  var h=load(LS.history,[]);
  var sect=$('recent-section');
  if(!h.length){ sect.style.display='none'; return; }
  sect.style.display='block';
  var list=$('recent-list'); list.innerHTML='';
  var seen={}, shown=0;
  h.forEach(function(rec){
    if(shown>=6 || seen[rec.id]) return;
    var it=byId(rec.id); if(!it) return;
    seen[rec.id]=1; shown++;
    var el=document.createElement('button'); el.className='recent-card';
    el.innerHTML='<div class="rc-cat">'+esc(it.category)+'</div><div class="rc-title">'+esc(it.title)+'</div>';
    el.onclick=function(){ showDetail(it); };
    list.appendChild(el);
  });
}
function esc(s){ return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }

/* ---------- 收藏 ---------- */
function isFav(id){ return load(LS.fav,[]).indexOf(id)>-1; }
function toggleFav(id){
  var f=load(LS.fav,[]), i=f.indexOf(id);
  if(i>-1){ f.splice(i,1); toast('已取消收藏'); } else { f.push(id); toast('已收藏'); }
  save(LS.fav,f); updateFavBtn(); renderStats(); renderMe();
}
function updateFavBtn(){
  if(!state.current) return;
  $('fav-btn').classList.toggle('faved', isFav(state.current.id));
  $('fav-btn').textContent = isFav(state.current.id) ? '♥' : '♡';
  $('d-fav').textContent = isFav(state.current.id) ? '♥ 已收下' : '♡ 收下这张';
}

/* ---------- 详情 ---------- */
function showDetail(item){
  state.current=item;
  $('d-cat').textContent=item.category;
  $('d-title').textContent=item.title;
  $('d-summary').textContent=item.summary;
  $('d-no').textContent='NO. '+item.id.replace('E','');
  $('d-time').textContent='⏱ '+item.duration;
  $('d-threshold').textContent=item.threshold;
  $('d-detail').textContent=item.detail;
  $('d-entry').textContent=item.entry;
  var src=$('d-source');
  if(item.sourceLevel==='platform-ai'){
    src.innerHTML='<b>平台一手</b> '+esc(item.platform||'平台内 AI')+' · '+esc(item.source||'');
    src.className='sheet-source platform';
    src.style.display='block';
  }else if(item.source||item.sourceLevel){
    src.innerHTML='<b>公开参考</b> '+esc(item.source||item.sourceLevel);
    src.className='sheet-source';
    src.style.display='block';
  }else{ src.style.display='none'; }
  // 内嵌即时内容：点开就能读到一整首诗 / 一段原文 / 一幅画的说明
  var pb=$('d-payload');
  if(item.payload){
    var pl=item.payload;
    var kindMap={poem:'诗词原文',prose:'文学片段',thought:'思想原文',visual:'一幅画',fact:'即时探索'};
    $('pl-kind').textContent=kindMap[pl.kind]||'内嵌内容';
    $('pl-work').textContent=(pl.author&&pl.author!=='—'?pl.author+' · ':'')+pl.work;
    $('pl-body').textContent=pl.body;
    $('pl-guide').textContent=pl.guide||'';
    pb.style.display='block';
  }else{ pb.style.display='none'; }
  var tags=$('d-tags'); tags.innerHTML='';
  (item.profileTags||item.tags||[]).forEach(function(t){ var s=document.createElement('span'); s.textContent='#'+t; tags.appendChild(s); });
  var done=load(LS.done,[]);
  $('d-done').textContent = done.indexOf(item.id)>-1 ? '✓ 已记下' : '✓ 我试过了';
  updateFavBtn();
  $('detail-overlay').style.display='flex';
}
function closeDetail(){ $('detail-overlay').style.display='none'; }

/* ---------- 我的页 ---------- */
function renderMe(){
  renderProfile(); renderFavList(); renderHistoryList(); renderStats();
}
function renderProfile(){
  var h=load(LS.history,[]), f=load(LS.fav,[]), freq={};
  h.forEach(function(rec){ var it=byId(rec.id); if(!it) return; (it.profileTags||it.tags).forEach(function(t){ freq[t]=(freq[t]||0)+1; }); });
  f.forEach(function(id){ var it=byId(id); if(it) (it.profileTags||it.tags).forEach(function(t){ freq[t]=(freq[t]||0)+2; }); });
  var arr=Object.keys(freq).map(function(k){ return [k,freq[k]]; }).sort(function(a,b){ return b[1]-a[1]; }).slice(0,8);
  var box=$('profile-chart');
  if(!arr.length){ box.innerHTML='<div class="chart-empty">还没有数据，去抽几张卡片吧 ✦</div>'; return; }
  var max=arr[0][1]; box.innerHTML='';
  arr.forEach(function(pair,idx){
    var row=document.createElement('div'); row.className='chart-row';
    var pct=Math.round(pair[1]/max*100);
    var cls=idx<3?' c'+(idx+1):'';
    row.innerHTML='<span class="chart-name">'+esc(pair[0])+'</span><div class="chart-bar-wrap"><div class="chart-bar'+cls+'" style="width:'+pct+'%"></div></div><span class="chart-num">'+pair[1]+'</span>';
    box.appendChild(row);
  });
}
function renderFavList(){
  var f=load(LS.fav,[]), box=$('fav-list');
  $('fav-count').textContent=f.length+' 条'; box.innerHTML='';
  if(!f.length){ box.innerHTML='<div class="empty-tip">还没有收藏，抽到喜欢的卡片点一下 ♡</div>'; return; }
  f.forEach(function(id){ var it=byId(id); if(it) box.appendChild(makeMeItem(it,'收藏')); });
}
function renderHistoryList(){
  var h=load(LS.history,[]), box=$('history-list');
  $('history-count').textContent=h.length+' 条'; box.innerHTML='';
  if(!h.length){ box.innerHTML='<div class="empty-tip">还没有点击记录</div>'; return; }
  var seen={},n=0;
  h.forEach(function(rec){
    if(n>=30) return;
    var it=byId(rec.id); if(!it) return;
    var key=rec.id; if(seen[key]) { n++; return; } seen[key]=1; n++;
    var el=makeMeItem(it, fmtTime(rec.time));
    el.querySelector('.mi-del').onclick=function(e){ e.stopPropagation(); };
    box.appendChild(el);
  });
}
function makeMeItem(it, meta){
  var el=document.createElement('div'); el.className='me-item';
  el.innerHTML='<span class="mi-idx">✦</span><div class="mi-body"><div class="mi-title">'+esc(it.title)+'</div><div class="mi-meta">'+esc(it.category)+' · '+esc(meta)+'</div></div><span class="mi-del">›</span>';
  el.onclick=function(){ showDetail(it); };
  return el;
}

/* ---------- AI 总结（本地降级） ---------- */
function tagStats(){
  var h=load(LS.history,[]), f=load(LS.fav,[]), freq={}, total=0;
  h.concat(f.map(function(id){ return {id:id}; })).forEach(function(rec){
    var it=byId(rec.id); if(!it) return;
    (it.profileTags||it.tags).forEach(function(t){ freq[t]=(freq[t]||0)+1; total++; });
  });
  return {freq:freq, total:total};
}
function localSummary(){
  var h=load(LS.history,[]), f=load(LS.fav,[]), done=load(LS.done,[]);
  if(!h.length){ return '你还没抽过卡。先随便抽一张，我就有东西可说了。'; }
  var st=tagStats();
  var top=Object.keys(st.freq).sort(function(a,b){return st.freq[b]-st.freq[a];}).slice(0,3);
  var d1=top[0]||'某个说不清的方向', d2=top[1]||'别的什么', d3=top[2]||'偶发的念头';
  function uniqTitles(ids,n){
    var out=[],seen={};
    ids.forEach(function(id){
      var it=byId(typeof id==='string'?id:id.id);
      if(it&&!seen[it.id]){ seen[it.id]=1; out.push(it.title.replace(/^[读看听做查认找写一]^/g,'')); }
    });
    return out.slice(0,n);
  }
  var recentTitles=uniqTitles(h,3), favTitles=uniqTitles(f,2), doneTitles=uniqTitles(done,1);
  var hours={}; h.forEach(function(r){ var hr=new Date(r.time).getHours(); hours[hr]=(hours[hr]||0)+1; });
  var peak=Object.keys(hours).sort(function(a,b){return hours[b]-hours[a];})[0];
  var when=peak==null?'':(Number(peak)>=22||Number(peak)<6?'看起来你常在夜里给自己找事做。':
    Number(peak)>=18?'你更像是在傍晚需要一点新东西。':Number(peak)<12?'你常常一早就开始翻。':'你多在白天抽空探索。');
  // 具体语气：说“你点了什么”，不说“你被某领域吸引”
  var out='最近你抽了 '+h.length+' 次。';
  if(recentTitles.length) out+=when+'印象里你点过《'+recentTitles.join('》《')+'》。';
  else out+=when+'。';
  out+='最常出现的是「'+d1+'」';
  if(top[1]) out+='，然后是「'+d2+'」';
  if(top[2]) out+='，偶尔还会拐到「'+d3+'」';
  out+='。';
  if(favTitles.length) out+='你收下了《'+favTitles.join('》《')+'》，这几张大概是真合你胃口。';
  else out+='目前还没有收藏，你更像是“点了才知道”的人。';
  if(doneTitles.length) out+='你已经真的去做了《'+doneTitles[0]+'》，这比点开重要多了。';
  var mood=(top.indexOf('自然')>-1||top.indexOf('生物')>-1)?'可能只是想抬头看看活的东西':
           (top.indexOf('手工')>-1||top.indexOf('烹饪')>-1||top.indexOf('创作')>-1)?'大概想要一点能拿在手里的完成感':
           (top.indexOf('诗词')>-1||top.indexOf('散文')>-1||top.indexOf('小说')>-1)?'大概想被几句话轻轻接住':
           '像是想在重复的日子里，给自己开一扇小窗';
  out+='把这些放在一起看，你'+mood+'。';
  var pool=ALL.filter(function(it){
    return (it.profileTags||[]).indexOf(d1)>-1 && !h.some(function(r){return r.id===it.id;});
  });
  if(pool.length){ var s=pool[Math.floor(Math.random()*pool.length)]; out+='下次可以试试《'+s.title+'》。'; }
  return out;
}
function todayKeyOf(ts){ var d=new Date(ts); return d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate(); }
function genSummary(){
  var box=$('ai-text'); box.classList.add('pending'); box.textContent='正在生成…';
  var api=$('api-url').value.trim();
  if(!api){ $('ai-mode').textContent='本地生成'; setTimeout(function(){ box.classList.remove('pending'); box.textContent=localSummary(); },500); return; }
  // 配置了接口则尝试网络调用，失败自动降级
  var s=tagStats();
  var body={ prompt:'根据一个大学生最近点击的探索卡标签频次 '+JSON.stringify(Object.entries(s.freq).sort(function(a,b){return b[1]-a[1];}).slice(0,8))+'，写一段150字左右、像朋友说话一样、有具体感的个人总结，中文。不要写“你被某领域吸引”，不要写系统腔。' };
  fetch(api,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
    .then(function(r){ return r.text(); })
    .then(function(t){ $('ai-mode').textContent='AI 生成'; box.classList.remove('pending'); box.textContent=t.slice(0,600)||localSummary(); })
    .catch(function(){ $('ai-mode').textContent='已降级为本地'; box.classList.remove('pending'); box.textContent=localSummary(); toast('网络不可用，已用本地模板生成'); });
}

/* ---------- 导航与页面切换 ---------- */
function go(page){
  state.page=page;
  $('page-explore').style.display = page==='explore'?'block':'none';
  $('page-me').style.display = page==='me'?'block':'none';
  document.querySelectorAll('.nav-item').forEach(function(b){ b.classList.toggle('active', b.dataset.page===page); });
  window.scrollTo(0,0);
  if(page==='me') renderMe();
}

/* ---------- 事件绑定 ---------- */
function bind(){
  var d=new Date();
  $('today-date').textContent=(d.getMonth()+1)+'.'+d.getDate()+' · '+['周日','周一','周二','周三','周四','周五','周六'][d.getDay()];
  renderChannels();
  $('draw-btn').onclick=doDraw;
  $('card-placeholder').onclick=doDraw;
  $('card-placeholder').setAttribute('role','button');
  $('card-placeholder').setAttribute('tabindex','0');
  $('fav-btn').onclick=function(){ if(!state.current){toast('先抽一张卡片吧');return;} toggleFav(state.current.id); };
  // 整张卡片都是触摸区：点哪里都能展开
  $('draw-card').onclick=function(e){
    if(!state.current) return;
    // 拖拽选中文字时不误触
    if(window.getSelection && String(window.getSelection()).length>0) return;
    showDetail(state.current);
  };
  $('draw-card').addEventListener('keydown',function(e){
    if((e.key==='Enter'||e.key===' ')&&state.current){ e.preventDefault(); showDetail(state.current); }
  });
  $('sheet-close').onclick=closeDetail;
  $('detail-overlay').onclick=function(e){ if(e.target===$('detail-overlay')) closeDetail(); };
  $('d-fav').onclick=function(){ if(state.current) toggleFav(state.current.id); };
  $('d-done').onclick=function(){
    if(!state.current) return;
    var d=load(LS.done,[]), id=state.current.id, i=d.indexOf(id);
    if(i>-1){ d.splice(i,1); toast('已取消「做过」'); } else { d.push(id); toast('已记下，你做过啦'); }
    save(LS.done,d); $('d-done').textContent = i>-1?'✓ 我试过了':'✓ 已记下'; renderStats();
  };
  $('entry-copy').onclick=function(){
    var t=$('d-entry').textContent;
    if(navigator.clipboard) navigator.clipboard.writeText(t).then(function(){toast('入口已复制');}).catch(function(){toast('复制失败，请手动选择');});
    else toast('请手动选择文字复制');
  };
  document.querySelectorAll('.nav-item').forEach(function(b){ b.onclick=function(){ go(b.dataset.page); }; });
  document.querySelector('.brand').onclick=function(){ go('explore'); };
  $('ai-gen-btn').onclick=genSummary;
  $('clear-data-btn').onclick=function(){
    if(!confirm('确定清空所有点击记录、收藏和做过标记？此操作不可撤销。')) return;
    [LS.history,LS.fav,LS.done,LS.recent].forEach(function(k){ localStorage.removeItem(k); });
    renderMe(); renderRecent(); toast('已清空'); go('explore'); $('card-placeholder').style.display='flex'; $('draw-card').style.display='none'; state.current=null;
  };
  var apiVal=load(LS.api,''); $('api-url').value=apiVal||'';
  $('api-url').addEventListener('change',function(){ save(LS.api,this.value.trim()); });
  applyTheme(load(LS.theme,'paper'));
  $('theme-toggle').onclick=function(){ renderThemeGrid(); $('theme-overlay').style.display='flex'; };
  $('theme-close').onclick=function(){ $('theme-overlay').style.display='none'; };
  $('theme-overlay').onclick=function(e){ if(e.target===$('theme-overlay')) $('theme-overlay').style.display='none'; };
  document.addEventListener('keydown',function(e){ if(e.key==='Escape') closeDetail(); });
}

/* ---------- 主题系统 ---------- */
var THEMES = [
  {key:'paper',   name:'暖纸', desc:'米白 · 赭石', bg:'#F7F3EC', card:'#FFFDF8', accent:'#B4623F', extra:'#6E7F63'},
  {key:'night',   name:'墨夜', desc:'深灰 · 暖橘', bg:'#1C1B19', card:'#272522', accent:'#D98A63', extra:'#93A687'},
  {key:'celadon', name:'青瓷', desc:'淡青 · 竹绿', bg:'#EEF2EE', card:'#FAFCF9', accent:'#4F7A62', extra:'#5E7F86'},
  {key:'blush',   name:'霞光', desc:'暖粉 · 玫瑰', bg:'#FAF1EF', card:'#FFFBF9', accent:'#B9616C', extra:'#8A7A9B'},
  {key:'indigo',  name:'靛蓝', desc:'冷白 · 藏蓝', bg:'#EEF1F6', card:'#FBFCFE', accent:'#3F628C', extra:'#5C7D72'},
];
function applyTheme(key){
  var ok=false;
  THEMES.forEach(function(t){ if(t.key===key) ok=true; });
  if(!ok) key='paper';
  document.body.setAttribute('data-theme', key);
  save(LS.theme, key);
}
function renderThemeGrid(){
  var cur=load(LS.theme,'paper');
  var grid=$('theme-grid'); grid.innerHTML='';
  THEMES.forEach(function(t){
    var b=document.createElement('button');
    b.className='theme-opt'+(t.key===cur?' active':'');
    b.innerHTML='<div class="theme-swatch" style="background:'+t.bg+'">'+
      '<i style="background:'+t.card+'"></i><i style="background:'+t.accent+'"></i><i style="background:'+t.extra+'"></i></div>'+
      '<span class="theme-name">'+t.name+'</span><span class="theme-desc">'+t.desc+'</span>'+
      (t.key===cur?'<span class="theme-current">当前</span>':'');
    b.onclick=function(){ applyTheme(t.key); renderThemeGrid(); toast('已切换到「'+t.name+'」'); };
    grid.appendChild(b);
  });
}

/* ---------- 启动 ---------- */
applyTheme(load(LS.theme,'paper'));
renderChannels(); renderStats(); renderRecent(); bind();
