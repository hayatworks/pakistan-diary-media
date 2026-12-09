const UD='۰۱۲۳۴۵۶۷۸۹';
const toU=s=>String(s);
const fromU=s=>s.replace(/[۰-۹]/g,d=>UD.indexOf(d));
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),ease=x=>{x=clamp(x,0,1);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
export class UI{
  constructor(root,W,H){this.r=root;this.W=W;this.H=H;const v=document.createElement('div');v.className='vig';root.appendChild(v);}
  mk(cls,html){const d=document.createElement('div');d.className='el '+cls;d.innerHTML=html;this.r.appendChild(d);d.dataset.base=getComputedStyle(d).transform;return d;}
  show(el,t,a,b,dur=.55){const p=Math.min(ease((t-a)/dur),ease((b-t)/dur));el.style.opacity=p;
    const base=el.dataset.base&&el.dataset.base!=='none'?el.dataset.base:'';el.style.transform=`${base} translateY(${(1-p)*28}px)`;}
  kicker(a,b){return this.mk('kick',`<div class="a">${a}</div><div class="b">${b}</div>`)}
  source(s){return this.mk('src',`<b>ذریعہ:</b> ${s}`)}
  tag(s){return this.mk('tag',s)}
  title(a,b,c){return this.mk('title',`<div class="a">${a}</div><div class="b">${b}</div><div class="c">${c}</div>`)}
  stats(rows,src){return this.mk('panel',rows.map(([n,t])=>`<div class="row"><div class="n" data-v="${n}">${n}</div><div class="t">${t}</div></div>`).join('')+`<div class="s">ذریعہ: ${src}</div>`)}
  count(el,t,a){const p=ease((t-a-0.2)/1.6);el.querySelectorAll('.n[data-v]').forEach(n=>{const v=n.dataset.v;const m=fromU(v).match(/[0-9.]+/);if(!m)return;
    const num=parseFloat(m[0]),dec=(m[0].split('.')[1]||'').length;n.textContent=toU(fromU(v).replace(m[0],(num*p).toFixed(dec)));});}
  loss(n,t,split,src){return this.mk('panel loss',`<div class="big"><div class="n">${n}</div><div class="t">${t}</div></div><div class="split">${split.map(([a,b])=>`<div><b>${a}</b><span>${b}</span></div>`).join('')}</div><div class="s">ذریعہ: ${src}</div>`)}
  claims(list){return list.map(([a,b,c],i)=>this.mk('claim c'+(i+1),`<div class="a">${a}</div><div class="b">${b}</div>${c?`<div class="c">${c}</div>`:''}`))}
  ownership(parts){const svg=`<svg width="300" height="300" viewBox="-150 -150 300 300"><circle r="110" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="46"/>${parts.map((p,i)=>`<circle class="seg" data-i="${i}" r="110" fill="none" stroke="${p[2]}" stroke-width="46" transform="rotate(-90)"/>`).join('')}<text y="16" text-anchor="middle" fill="#fff" font-size="40" font-weight="700" font-family="U">ملکیت</text></svg>`;
    const el=this.mk('own',`<div>${svg}</div><div><h3>ریکوڈک کی ملکیت</h3>${parts.map(p=>`<div class="li"><i style="background:${p[2]}"></i><b>${toU(p[0])}%</b>${p[1]}</div>`).join('')}</div>`);el._parts=parts;return el;}
  ring(el,t,a){const C=2*Math.PI*110;let acc=0;const p=ease((t-a-0.2)/2.2);el.querySelectorAll('.seg').forEach((s,i)=>{const frac=el._parts[i][0]/100;
    const len=Math.max(0,Math.min(frac,p-acc))*C;s.setAttribute('stroke-dasharray',`${len} ${C}`);s.setAttribute('stroke-dashoffset',`${-acc*C}`);acc+=frac;});}
  stamp(a,b){return this.mk('stamp',`<div class="a">${a}</div><div class="b">${b}</div>`)}
  quote(a,b){return this.mk('quote',`<div class="a">«${a}»</div><div class="b">— ${b}</div>`)}
  question(a){return this.mk('question',a)}
  labels(){const ui=this;return{add:(txt,cls='')=>ui.mk('lbl '+cls,txt),
    at:(el,v,cam,op)=>{cam.updateMatrixWorld();const s=v.clone().project(cam);const x=(s.x+1)/2*ui.W,y=(1-s.y)/2*ui.H;
      el.style.left=x+'px';el.style.top=y+'px';el.style.transform=`translate(-50%,calc(-100% - 18px)) translateY(${(1-ease(op))*16}px)`;el.style.opacity=s.z<1?ease(op):0;}};}
}
