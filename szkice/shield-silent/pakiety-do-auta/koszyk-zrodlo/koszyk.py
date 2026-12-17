"""koszyk.json -> koszyk.md i koszyk.html (jedna strona bez sieci i bez zewnętrznych skryptów).
Uruchom: python3 -I koszyk.py   (z folderu koszyk-zrodlo; czyta i pisze w folderze nadrzędnym)
"""
import html
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(D)
K = json.load(open(os.path.join(P, "koszyk.json"), encoding="utf-8"))


def zl(v):
    s = f"{v:,.2f}".replace(",", " ").replace(".", ",")
    return s + " zł"


def suma_pozycji(p):
    return round(p["ilosc"] * p["cena_zl"], 2)


def suma_sklepu(s):
    return round(sum(suma_pozycji(p) for p in s["pozycje"]) + (s.get("dostawa_zl") or 0), 2)


# ---------- Markdown ----------
def md():
    o = [f"# Koszyk: pakiet do auta", "",
         f"Stan: {K['data']}. {K['opis']}", ""]
    for L in K["listy"]:
        tot = sum(suma_sklepu(s) for s in L["sklepy"])
        o += [f"## {L['nazwa']}", "", L["opis"], "", f"**Razem: {zl(tot)}** (z dostawą tam, gdzie jest znana).", ""]
        for s in L["sklepy"]:
            o += [f"### {s['sklep']}: {zl(suma_sklepu(s))}", ""]
            o += ["| Produkt | Ilość | Cena | Suma | Link |", "|---|---:|---:|---:|---|"]
            for p in s["pozycje"]:
                o.append(f"| {p['produkt']} | {p['ilosc']} × {p['jednostka']} | {zl(p['cena_zl'])} | {zl(suma_pozycji(p))} | [otwórz]({p['url']}) |")
            dost = s.get("dostawa")
            o.append("")
            o.append(f"Dostawa: {dost}" if dost else "Dostawa: nieznana, sprawdź w koszyku sklepu.")
            for u in s.get("uwagi", []):
                o.append(f"- {u}")
            for p in s["pozycje"]:
                for u in p.get("uwagi", []):
                    o.append(f"- {p['produkt_krotko']}: {u}")
            o.append("")
        for u in L.get("uwagi", []):
            o.append(f"- {u}")
        o.append("")
    o += ["## Uwagi ogólne", ""] + [f"- {u}" for u in K["uwagi"]] + [""]
    return "\n".join(o)


# ---------- HTML ----------
CSS = """
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:#080909;color:#f6f4ef;font:15px/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Inter,Arial,sans-serif}
main{max-width:560px;margin:0 auto;padding:16px 14px 120px}
h1{font-size:20px;margin:4px 0 2px;letter-spacing:.02em}
.stan{color:#a9a7a2;font-size:13px;margin:0 0 14px}
.tabs{display:flex;gap:8px;margin:0 0 14px}
.tabs button{flex:1;min-height:46px;border:1px solid #3a3b3b;background:#111212;color:#f6f4ef;font:600 15px inherit;border-radius:10px;font-family:inherit}
.tabs button.on{border-color:#ff2638;box-shadow:inset 0 -3px 0 #ff2638}
.opis{color:#cfcdc8;font-size:13.5px;margin:0 0 12px}
.sklep{border:1px solid #2a2b2b;border-radius:12px;padding:12px;margin:0 0 12px;background:#0f1010}
.sh{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.sh h2{font-size:16px;margin:0}
.sh .s{font-weight:700;white-space:nowrap}
.poz{border-top:1px solid #222323;padding:10px 0 4px;margin-top:10px}
.poz:first-of-type{border-top:0;margin-top:4px}
.pn{font-weight:600}
.pc{color:#a9a7a2;font-size:13px}
.row{display:flex;align-items:center;gap:10px;margin:8px 0 2px}
.row input{width:78px;min-height:42px;font:600 16px inherit;font-family:inherit;text-align:center;border-radius:8px;border:1px solid #3a3b3b;background:#080909;color:#f6f4ef}
.row .x{color:#a9a7a2;font-size:13px;flex:1}
.row .ps{font-weight:600;white-space:nowrap}
.uw{color:#cfcdc8;font-size:12.5px;margin:6px 0 0;padding-left:16px}
.uw li{margin:2px 0}
.dost{color:#a9a7a2;font-size:12.5px;margin-top:8px}
a.btn{display:block;text-align:center;min-height:48px;line-height:48px;margin-top:10px;border-radius:10px;background:#ff2638;color:#fff;text-decoration:none;font-weight:700;font-size:15px}
a.btn2{display:inline-block;color:#f6f4ef;font-size:13px;margin-top:4px}
.razem{position:fixed;left:0;right:0;bottom:0;background:#080909;border-top:1px solid #ff2638;padding:12px 16px calc(12px + env(safe-area-inset-bottom))}
.razem div{max-width:560px;margin:0 auto;display:flex;justify-content:space-between;font-size:17px;font-weight:700}
.razem small{display:block;max-width:560px;margin:2px auto 0;color:#a9a7a2;font-weight:400;font-size:12px}
.ogolne{color:#a9a7a2;font-size:12.5px;padding-left:16px}
"""

JS = """
const K=DATA;let cur=0;
const zl=v=>v.toLocaleString('pl-PL',{minimumFractionDigits:2,maximumFractionDigits:2})+' zł';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function render(){
  document.querySelectorAll('.tabs button').forEach((b,i)=>b.classList.toggle('on',i===cur));
  const L=K.listy[cur];let h='<p class="opis">'+esc(L.opis)+'</p>';
  L.sklepy.forEach((s,si)=>{
    h+='<section class="sklep"><div class="sh"><h2>'+esc(s.sklep)+'</h2><span class="s" id="s'+si+'"></span></div>';
    s.pozycje.forEach((p,pi)=>{
      h+='<div class="poz"><div class="pn">'+esc(p.produkt)+'</div><div class="pc">'+zl(p.cena_zl)+' za '+esc(p.jednostka)+'</div>'
       +'<div class="row"><input type="number" inputmode="numeric" min="0" step="1" value="'+p.ilosc+'" data-s="'+si+'" data-p="'+pi+'" aria-label="Ilość">'
       +'<span class="x">× '+esc(p.jednostka)+'</span><span class="ps" id="p'+si+'_'+pi+'"></span></div>';
      const u=(p.uwagi||[]);if(u.length)h+='<ul class="uw">'+u.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>';
      if(s.pozycje.length>1)h+='<a class="btn2" href="'+esc(p.url)+'" target="_blank" rel="noopener">Produkt: otwórz stronę ›</a>';
      h+='</div>';});
    const u=(s.uwagi||[]);if(u.length)h+='<ul class="uw">'+u.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>';
    h+='<div class="dost">Dostawa: '+esc(s.dostawa||'nieznana, sprawdź w koszyku sklepu')+'</div>';
    h+='<a class="btn" href="'+esc(s.pozycje.length>1?(s.url||s.pozycje[0].url):s.pozycje[0].url)+'" target="_blank" rel="noopener">Otwórz sklep</a></section>';});
  h+='<ul class="ogolne">'+(L.uwagi||[]).concat(K.uwagi).map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul>';
  document.getElementById('lista').innerHTML=h;
  document.querySelectorAll('#lista input').forEach(i=>i.addEventListener('input',e=>{
    const t=e.target;let v=parseInt(t.value,10);if(isNaN(v)||v<0)v=0;
    K.listy[cur].sklepy[t.dataset.s].pozycje[t.dataset.p].ilosc=v;sumy();}));
  sumy();}
function sumy(){
  const L=K.listy[cur];let tot=0;
  L.sklepy.forEach((s,si)=>{let st=0;
    s.pozycje.forEach((p,pi)=>{const v=Math.round(p.ilosc*p.cena_zl*100)/100;st+=v;document.getElementById('p'+si+'_'+pi).textContent=zl(v);});
    const anyQ=s.pozycje.some(p=>p.ilosc>0);if(anyQ&&s.dostawa_zl)st+=s.dostawa_zl;
    document.getElementById('s'+si).textContent=zl(st);tot+=st;});
  document.getElementById('tot').textContent=zl(tot);
  document.getElementById('totn').textContent=L.nazwa;}
document.querySelectorAll('.tabs button').forEach((b,i)=>b.addEventListener('click',()=>{cur=i;render();window.scrollTo(0,0);}));
render();
"""


def html_page():
    data = json.dumps(K, ensure_ascii=False).replace("</", "<\\/")
    tabs = "".join(f"<button type=\"button\">{html.escape(L['nazwa_krotka'])}</button>" for L in K["listy"])
    return f"""<!doctype html>
<html lang="pl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Koszyk: pakiet do auta</title><style>{CSS}</style></head>
<body><main>
<h1>Koszyk: pakiet do auta</h1>
<p class="stan">Ceny z {html.escape(K['data'])}. Nic nie zamówione. Zmień ilość, sumy liczą się same.</p>
<div class="tabs">{tabs}</div>
<div id="lista"></div>
</main>
<div class="razem"><div><span>Razem</span><span id="tot"></span></div><small id="totn"></small></div>
<script>const DATA={data};{JS}</script>
</body></html>
"""


if __name__ == "__main__":
    for name, txt in (("koszyk.md", md()), ("koszyk.html", html_page())):
        f = os.path.join(P, name)
        open(f, "w", encoding="utf-8").write(txt)
        os.chmod(f, 0o660)
    for L in K["listy"]:
        print(L["nazwa"], zl(sum(suma_sklepu(s) for s in L["sklepy"])))
