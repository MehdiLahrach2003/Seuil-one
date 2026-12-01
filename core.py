import re
from decimal import Decimal as D, ROUND_FLOOR

def number(s):
    return D(re.sub(r'\s','',s).replace(',','.'))

def valid_isin(s):
    if not re.fullmatch(r'[A-Z]{2}[A-Z0-9]{9}[0-9]',s): return False
    digits=''.join(str(ord(c)-55) if c.isalpha() else c for c in s)
    return sum(int(c)*(1+i%2)//10+int(c)*(1+i%2)%10 for i,c in enumerate(reversed(digits)))%10==0

def parse(text):
    text=' '.join(text.split())
    if not re.search(r'Market.Order\s+Achat|Limit.Order\s+Achat|Stop.Order\s+Achat|\bAchat\b',text,re.I) or re.search(r'Market.Order\s+Vente|Limit.Order\s+Vente|Stop.Order\s+Vente',text,re.I): raise ValueError('Relevé d’achat requis.')
    m=re.search(r'\b(Long|Short|Court)\s+([\d.,]+)\s*(?:\$|€|USD|EUR)\s+ISIN\s*:\s*([A-Z]{2}[A-Z0-9]{10})\s+([\d\s.,]+?)\s*titre\(s\)\s+([\d.,]+)\s*EUR\s+([\d\s.,]+?)\s*EUR',text,re.I)
    f=re.search(r'Frais fixes par ordre\s*[-−]?\s*([\d.,]+)\s*EUR',text,re.I)
    if not m or not f: raise ValueError('Format non reconnu : utiliser le PDF Facturation original, pas le document de coûts.')
    direction,level,isin,q,p,total=m.groups(); q,p,total,fee=map(number,(q,p,total,f[1]))
    if not valid_isin(isin.upper()) or q<=0 or p<=0 or fee<0 or abs(q*p-total)>D('.01'): raise ValueError('Données incohérentes : vérifier le relevé.')
    return dict(isin=isin.upper(),direction='Long' if direction.lower()=='long' else 'Short',q=q,p=p,total=total,fee=fee)

def calculate(q,total,buy,sell,goal=D('0'),tick=D('.01')):
    if q<=0 or total<=0 or min(buy,sell,goal)<0 or tick<=0: raise ValueError('Valeurs invalides.')
    exact=(total+buy+sell+goal)/q
    alert=(exact/tick).to_integral_value(rounding=ROUND_FLOOR)*tick+tick
    return exact,alert,q*alert-total-buy-sell

