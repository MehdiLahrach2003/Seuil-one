import streamlit as st
import pymupdf, html
from decimal import Decimal as D
from core import parse, calculate
st.set_page_config(page_title='SEUIL',page_icon='◈',layout='centered',initial_sidebar_state='collapsed')
st.markdown('''<style>
.stApp{background:radial-gradient(ellipse at 50% 0%,#20352e 0%,#101817 45%,#090f10 80%);color:#eaf1ee;font-family:system-ui,sans-serif}.block-container{max-width:560px;padding:5rem 1.4rem 3rem}header[data-testid=stHeader]{background:transparent}#MainMenu,footer,[data-testid=stToolbar]{display:none}.brand{text-align:center;font-size:15px;letter-spacing:.35em;font-weight:800;color:#a6f1cb;margin-bottom:36px}.logo{display:inline-block;width:11px;height:11px;background:#a6f1cb;transform:rotate(45deg);margin-right:12px;border-radius:2px}[data-testid=stFileUploaderDropzone]{border:1px dashed #465956;border-radius:22px;background:#111b20;padding:22px}[data-testid=stFileUploaderDropzone] button{border:0;border-radius:12px;background:#a6f1cb;color:#0b2117;font-weight:800}.tile{margin-top:22px;border:1px solid #385347;border-radius:30px;padding:38px 20px;text-align:center;background:linear-gradient(145deg,#20372b,#111d1a);box-shadow:0 20px 60px #0003}.label{font-size:11px;letter-spacing:.18em;font-weight:800;color:#a9bcb7}.price{font-size:clamp(58px,13vw,96px);letter-spacing:-.075em;font-weight:800;color:#a6f1cb;line-height:1.15;font-variant-numeric:tabular-nums;margin:16px 0}.meta{font-size:12px;color:#a0b1b3}.instrument{text-align:center;font-size:12px;letter-spacing:.1em;color:#9eb0ae;margin-top:24px}@media(max-width:540px){.block-container{padding-top:2.5rem}.tile{padding:30px 14px}}
</style><div class="brand"><span class="logo"></span>SEUIL</div>''',unsafe_allow_html=True)
f=st.file_uploader('Importer la facturation Trade Republic',type=['pdf'])
def tile(price):
    st.markdown(f'<div class="tile"><div class="label">ALERTE · PRODUIT DÉRIVÉ</div><div class="price">{price}</div><div class="meta">Prix de vente · frais de transaction inclus*</div></div>',unsafe_allow_html=True)
if not f: tile('—'); st.stop()
try:
    if f.size>10_000_000: raise ValueError()
    with pymupdf.open(stream=f.getvalue(),filetype='pdf') as doc:
        text=' '.join(p.get_text(sort=True) for p in doc); fallback=' '.join(p.get_text() for p in doc)
    try: d=parse(text)
    except ValueError: d=parse(fallback)
    _,target,_=calculate(d['q'],d['total'],d['fee'],D('1'))
except Exception:
    st.error('Relevé d’achat PDF non reconnu.'); st.stop()
st.markdown(f'<div class="instrument">{html.escape(d["isin"])} · {d["direction"].upper()}</div>',unsafe_allow_html=True)
tile(f'{target:.2f}'.replace('.',',')+' €')
st.caption('* Vente supposée à 1 € de frais, pas de 0,01 €, hors fiscalité. Le prix d’alerte ne garantit pas le prix d’exécution.')
