"""Página do ARA 860: prateleira de mercearia artesanal.

Tábuas de madeira com veios, potes de vidro com rótulos desenhados em
SVG inline, etiquetas de preço penduradas por barbante e uma caderneta
de pedidos ao lado para montar o rótulo. Sem CDN, sem rede externa.
"""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 860 · Rótulos &amp; Etiquetas</title>
<style>
:root{--parede:#efe3c8;--madeira:#8a5a33;--madeira-escura:#6e4423;
--papel:#fbf3dd;--tinta:#3d2b1f;--terra:#b4552d;--verde:#5c7247;--mostarda:#d9a441}
*{box-sizing:border-box}body{margin:0;font-family:Georgia,'Times New Roman',serif;
background:var(--parede);color:var(--tinta)}
header{padding:22px 28px 4px;display:flex;justify-content:space-between;
align-items:flex-end;flex-wrap:wrap;gap:8px}
h1{margin:0;font-size:34px;letter-spacing:.5px}h1 .n{color:var(--terra)}
.slogan{font-style:italic;margin:4px 0 0;color:#6b5138}
.placa{border:2px solid var(--madeira-escura);background:var(--papel);
padding:6px 14px;border-radius:4px;transform:rotate(-1.2deg);font-size:14px}
main{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(320px,.9fr);
gap:22px;padding:16px 28px 30px;align-items:start}
@media(max-width:900px){main{grid-template-columns:1fr}}
.prateleira{margin-bottom:8px}
.potes{display:flex;gap:26px;justify-content:space-around;align-items:flex-end;
padding:0 18px;min-height:196px}
.pote{cursor:pointer;text-align:center;background:none;border:none;font:inherit;
padding:0;position:relative;transition:transform .18s}
.pote:hover,.pote:focus-visible{transform:translateY(-6px)}
.pote.ativo{transform:translateY(-6px)}
.pote.ativo .vidro{outline:3px dashed var(--terra);outline-offset:4px}
.tampa{width:74px;height:16px;margin:0 auto;border-radius:4px 4px 0 0;
background:repeating-linear-gradient(90deg,#a33f24 0 8px,#fbf3dd 8px 16px);
border:1px solid #7c2d18}
.vidro{width:118px;height:148px;margin:0 auto;border:3px solid rgba(90,110,95,.75);
border-top:none;border-radius:6px 6px 18px 18px;position:relative;overflow:hidden;
background:linear-gradient(100deg,rgba(255,255,255,.55),rgba(255,255,255,.08) 40%,rgba(255,255,255,.35) 75%,rgba(255,255,255,.05))}
.conteudo{position:absolute;inset:14px 6px 4px;border-radius:4px 4px 14px 14px}
.rotulo-pote{position:absolute;left:9px;right:9px;top:44px;background:var(--papel);
border:2px solid var(--terra);border-radius:8px;padding:7px 4px 6px;
box-shadow:0 1px 3px rgba(61,43,31,.35)}
.rotulo-pote b{display:block;font-size:13.5px;line-height:1.15}
.rotulo-pote span{font-size:11px;letter-spacing:1.5px;text-transform:uppercase}
.etiqueta{position:absolute;right:-16px;top:34px;background:#fff8e6;
border:1.5px solid #b98d4f;border-radius:3px;padding:3px 8px;font-size:14px;
transform:rotate(9deg);box-shadow:0 2px 4px rgba(61,43,31,.3)}
.etiqueta::before{content:"";position:absolute;left:-14px;top:2px;width:16px;
height:1.5px;background:#8a6d4f;transform:rotate(-32deg);transform-origin:right}
.tabua{height:20px;border-radius:3px;border:1px solid var(--madeira-escura);
background:repeating-linear-gradient(93deg,var(--madeira) 0 46px,#7d5029 46px 50px,#96653a 50px 110px);
box-shadow:0 7px 9px rgba(61,43,31,.35)}
.suporte{display:flex;justify-content:space-between;padding:0 42px}
.suporte i{width:14px;height:26px;background:var(--madeira-escura);
clip-path:polygon(0 0,100% 0,100% 35%,35% 100%,0 100%)}
.caderneta{background:var(--papel);border:1px solid #c9b183;border-radius:6px;
padding:18px 20px 20px;box-shadow:3px 4px 0 rgba(138,90,51,.35);
background-image:repeating-linear-gradient(transparent 0 30px,rgba(138,109,79,.22) 30px 31px)}
.caderneta h2{margin:0 0 4px;font-size:22px}
.caderneta p{margin:0 0 12px;font-size:14px;color:#6b5138}
label{display:block;font-size:13px;letter-spacing:1px;text-transform:uppercase;
margin:10px 0 3px;color:#6b5138}
input,textarea{width:100%;font:inherit;font-size:15px;padding:6px 8px;
border:1px solid #b98d4f;border-radius:4px;background:#fffdf4;color:var(--tinta)}
.dupla{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.tripla{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}
button.acao{margin-top:16px;width:100%;font:inherit;font-size:17px;cursor:pointer;
background:var(--terra);color:#fff8e6;border:2px solid #7c2d18;border-radius:6px;
padding:10px}button.acao:hover{background:#9c4723}
.vira{display:flex;gap:8px;margin:14px 0 8px}
.vira button{flex:1;font:inherit;cursor:pointer;padding:7px;border-radius:20px;
border:2px solid var(--verde);background:transparent;color:var(--verde)}
.vira button.ativo{background:var(--verde);color:#fff8e6}
#previa svg{width:100%;height:auto;display:block}
#resultado{font-size:14.5px;line-height:1.5}
#resultado .ok{color:var(--verde);font-weight:bold}
#resultado .erro{color:#a33f24}#resultado .aviso{color:#9a6b12}
.folha{display:grid;gap:5px;background:#fffdf6;border:2px solid #8a6d4f;
padding:12px;margin-top:8px}
.folha i{display:block;height:34px;border:1.5px solid var(--terra);border-radius:5px;
background:var(--papel)}
footer{padding:0 28px 24px;font-size:13.5px;color:#6b5138}
</style></head><body>
<header>
<div><h1><span class="n">ARA 860</span> · Rótulos &amp; Etiquetas</h1>
<p class="slogan">Identidade para produtos artesanais — da prateleira para a folha A4.</p></div>
<div class="placa">127.0.0.1:8600 · 100% local · dados de exemplo são fictícios</div>
</header>
<main>
<section aria-label="Prateleira da mercearia">
<div class="prateleira"><div class="potes" id="potes"></div>
<div class="tabua"></div><div class="suporte"><i></i><i></i></div></div>
<div class="prateleira"><div class="potes" id="potes2"></div>
<div class="tabua"></div><div class="suporte"><i></i><i></i></div></div>
<p style="font-size:14px;color:#6b5138">Clique num pote para carregar o produto
na caderneta. Os três produtos da prateleira são fictícios, só de exemplo.</p>
</section>
<section class="caderneta" aria-label="Caderneta de pedidos">
<h2>Caderneta do rótulo</h2>
<p>Preencha, confira os campos obrigatórios e veja quantos cabem na folha A4.</p>
<label for="nome">Nome do produto *</label><input id="nome">
<div class="dupla"><div><label for="marca">Marca</label><input id="marca"></div>
<div><label for="peso">Peso líquido *</label><input id="peso" placeholder="240 g"></div></div>
<label for="ingredientes">Ingredientes * (separados por vírgula)</label>
<textarea id="ingredientes" rows="2"></textarea>
<div class="dupla"><div><label for="alergenos">Alergênicos</label><input id="alergenos"></div>
<div><label for="conservacao">Conservação</label><input id="conservacao"></div></div>
<div class="dupla"><div><label for="lote">Lote *</label><input id="lote"></div>
<div><label for="validade">Validade *</label><input id="validade" type="date"></div></div>
<div class="dupla"><div><label for="produtor">Produtor *</label><input id="produtor"></div>
<div><label for="endereco">Endereço</label><input id="endereco"></div></div>
<div class="tripla"><div><label for="largura">Largura mm</label>
<input id="largura" type="number" value="80" min="10"></div>
<div><label for="altura">Altura mm</label>
<input id="altura" type="number" value="50" min="10"></div>
<div><label for="sangria">Sangria mm</label>
<input id="sangria" type="number" value="3" min="0"></div></div>
<button class="acao" id="gerar">Carimbar o rótulo</button>
<div class="vira"><button id="btn-frente" class="ativo">Frente</button>
<button id="btn-verso">Verso</button></div>
<div id="previa" aria-live="polite"></div>
<div id="resultado" aria-live="polite"></div>
</section>
</main>
<footer>A conferência de campos é um auxílio de completude — não substitui a
legislação de rotulagem vigente nem orientação profissional. Nada sai desta
máquina: sem rede externa, sem telemetria.</footer>
<script>
const PRODUTOS=[
{nome:"Geleia de Jabuticaba",marca:"Quintal da Vó Lina",peso:"240 g",preco:"R$ 18,00",
 cor:"#7a3049",conteudo:"#4a1f33",ingredientes:"jabuticaba, açúcar mascavo, suco de limão",
 alergenos:"",conservacao:"Após aberto, manter refrigerado e consumir em 30 dias.",
 lote:"GJ-2026-014",validade:"2027-06-30",produtor:"Quintal da Vó Lina (fictício)",
 endereco:"Estrada do Pomar, 123 — Vila Exemplo/SP"},
{nome:"Mel de Flor de Laranjeira",marca:"Apiário Serra Clara",peso:"500 g",preco:"R$ 32,00",
 cor:"#b4552d",conteudo:"#e0a52e",ingredientes:"mel de abelhas",alergenos:"",
 conservacao:"Guardar em local fresco, longe do sol.",lote:"ML-2026-007",
 validade:"2028-01-31",produtor:"Apiário Serra Clara (fictício)",
 endereco:"Sítio Boa Vista, km 4 — Serra Exemplo/MG"},
{nome:"Pesto de Manjericão",marca:"Horta da Praça",peso:"180 g",preco:"R$ 24,00",
 cor:"#5c7247",conteudo:"#4d6b35",ingredientes:"manjericão, azeite, castanha-de-caju, queijo parmesão, alho, sal",
 alergenos:"castanha-de-caju, leite",conservacao:"Manter refrigerado entre 2 °C e 8 °C.",
 lote:"PE-2026-021",validade:"2027-03-15",produtor:"Horta da Praça (fictício)",
 endereco:"Rua das Hortênsias, 45 — Cidade Exemplo/PR"}];
let atual=0, svgs={frente:"",verso:""}, lado="frente";
const $=id=>document.getElementById(id);
function pote(p,i){
  const b=document.createElement("button");b.className="pote"+(i===atual?" ativo":"");
  b.setAttribute("aria-label","Carregar "+p.nome);
  b.innerHTML=`<span class="etiqueta">${p.preco}</span><div class="tampa"></div>
  <div class="vidro"><div class="conteudo" style="background:${p.conteudo}"></div>
  <div class="rotulo-pote" style="border-color:${p.cor}">
  <span style="color:${p.cor}">${p.marca}</span><b>${p.nome}</b>
  <span>${p.peso}</span></div></div>`;
  b.onclick=()=>{atual=i;preencher();desenharPotes();gerar();};
  return b;}
function desenharPotes(){
  $("potes").replaceChildren(pote(PRODUTOS[0],0),pote(PRODUTOS[1],1));
  $("potes2").replaceChildren(pote(PRODUTOS[2],2));}
function preencher(){const p=PRODUTOS[atual];
  for(const k of ["nome","marca","peso","ingredientes","alergenos","conservacao",
    "lote","validade","produtor","endereco"]) $(k).value=p[k];}
function lista(v){return v.split(",").map(s=>s.trim()).filter(Boolean);}
async function gerar(){
  const corpo={produto:{nome:$("nome").value,marca:$("marca").value,
    peso_liquido:$("peso").value,ingredientes:lista($("ingredientes").value),
    alergenos:lista($("alergenos").value),conservacao:$("conservacao").value,
    lote:$("lote").value,validade:$("validade").value,
    produtor:{nome:$("produtor").value,endereco:$("endereco").value},
    cor:PRODUTOS[atual].cor},
    impressao:{largura_mm:+$("largura").value,altura_mm:+$("altura").value,
    sangria_mm:+$("sangria").value}};
  const r=await fetch("/api/rotulo",{method:"POST",
    headers:{"Content-Type":"application/json"},body:JSON.stringify(corpo)});
  const d=await r.json();
  if(!r.ok){$("resultado").innerHTML=`<p class="erro">${d.erro||"erro"}</p>`;return;}
  svgs={frente:d.frente_svg,verso:d.verso_svg};mostrar();
  const v=d.validacao,g=d.grade;
  let h=v.valido?`<p class="ok">✓ Todos os campos obrigatórios preenchidos.</p>`
    :v.erros.map(e=>`<p class="erro">✗ ${e}</p>`).join("");
  h+=v.avisos.map(a=>`<p class="aviso">⚠ ${a}</p>`).join("");
  h+=`<p><b>Grade A4 (${g.orientacao}):</b> ${g.colunas} × ${g.linhas} =
    <b>${g.total} rótulos por folha</b>, aproveitamento de
    ${g.aproveitamento_pct}% (margem ${g.margem_mm} mm, sangria
    ${g.sangria_mm} mm, respiro ${g.espacamento_mm} mm).</p>`;
  h+=`<div class="folha" style="grid-template-columns:repeat(${g.colunas},1fr)">`
    +"<i></i>".repeat(g.total)+"</div>";
  $("resultado").innerHTML=h;}
function mostrar(){$("previa").innerHTML=svgs[lado];
  $("btn-frente").classList.toggle("ativo",lado==="frente");
  $("btn-verso").classList.toggle("ativo",lado==="verso");}
$("btn-frente").onclick=()=>{lado="frente";mostrar();};
$("btn-verso").onclick=()=>{lado="verso";mostrar();};
$("gerar").onclick=gerar;
desenharPotes();preencher();gerar();
</script></body></html>
"""
