from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from sistema import BASE,NAMES,FIELDS,validation,metrics,cases,y,X

def gerar(logs,path,samples=None):
 samples=samples or {}; paired=[v for v,r in samples.items() if r is not None and (v,0) in logs and (v,1) in logs]
 s=getSampleStyleSheet(); s['Title'].textColor=colors.HexColor('#14354b'); s['Heading2'].textColor=colors.HexColor('#14354b'); flow=[]
 def p(t,sty='BodyText'): flow.append(Paragraph(t,s[sty])); flow.append(Spacer(1,7))
 def table(rows,widths=None):
  t=Table(rows,colWidths=widths,repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#14354b')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),8),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#edf3f7'),colors.white]),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('ALIGN',(1,0),(-1,-1),'CENTER')])); flow.append(t); flow.append(Spacer(1,10))
 p('SISTEMAS DE APOIO À DECISÃO | 2026','Heading2'); p('Classificação acadêmica de tumores mamários','Title'); p('Árvore de Decisão × Regressão Logística'); p('Autores: __________________________________________'); p('Status: '+(f'{2*len(paired)} testes manuais pareados registrados' if len(paired)>=12 else 'RELATÓRIO PRELIMINAR — testes manuais pendentes'))
 p('1. Objetivo e problema','Heading2'); p('Comparar dois classificadores binários para distinguir amostras benignas (0) de malignas (1), utilizando cinco características quantitativas extraídas de imagens digitalizadas de punção aspirativa. A ferramenta é exclusivamente educacional e não realiza diagnóstico clínico.')
 p('2. Base de dados','Heading2'); p('Breast Cancer Wisconsin (Diagnostic), UCI Machine Learning Repository. 569 amostras, sendo 212 malignas e 357 benignas. Foi utilizada a cópia oficial distribuída pelo scikit-learn. <link href="https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic" color="blue">Acessar base UCI</link>.')
 p('3. Metodologia','Heading2'); p('Foram selecionadas cinco variáveis médias: raio, textura, suavidade, concavidade e pontos côncavos. Divisão estratificada 80/20, semente 42: 455 amostras de treinamento e 114 de teste. Árvore com profundidade máxima 4 e mínimo de 5 amostras por folha; regressão logística com padronização ajustada somente no treino e máximo de 1.000 iterações. Classe positiva: maligno. A interface oferece as 114 amostras reservadas e aceita entradas livres. As métricas manuais incluem somente entradas com classe real conhecida e classificadas pelos dois métodos. Classes externas são informadas pelo usuário e não verificadas pelo programa.')
 p('4. Validação automática complementar (114 amostras)','Heading2'); table([['Método','VP','FP','VN','FN','Precisão','Recall','F1']]+[[n,*v[:4],*[f'{z:.3f}' for z in v[4:]]] for n,v in zip(['Árvore','Regressão'],validation)])
 p('A validação automática não substitui os 24 testes manuais exigidos.'); flow.append(PageBreak()); p('5. Interface e procedimento','Heading2')
 if (BASE/'interface.png').exists(): flow.append(Image(str(BASE/'interface.png'),width=480,height=347)); p('Figura 1. Captura real da interface inicial, antes dos testes manuais.')
 p('Passo 1: selecione qualquer amostra da tabela ou digite os cinco valores e informe a classe real, se conhecida. Passo 2: selecione Árvore de Decisão e clique em Classificar e registrar. Passo 3: altere para Regressão Logística e classifique novamente. Passo 4: repita para pelo menos 12 entradas distintas. O sistema registra cada resultado e calcula as métricas. Ao concluir, gere o PDF final.')
 p('Para documentar o passo a passo real, capture a tela após uma classificação em cada método e salve na pasta do sistema como arvore.png e regressao.png antes de gerar o PDF final.')
 for f,n in [('arvore.png','Árvore de Decisão'),('regressao.png','Regressão Logística')]:
  if (BASE/f).exists(): flow.append(PageBreak()); p('Evidência de utilização: '+n,'Heading2'); im=Image(str(BASE/f)); im._restrictSize(480,650); flow.append(im)
 flow.append(PageBreak()); p(f'6. Experimento manual — {len(paired)} entradas, {2*len(paired)} classificações pareadas','Heading2'); table([['Caso','Raio','Textura','Suav.','Concav.','Pontos','Real','Árvore','Reg.']]+[[i+1,*[f'{z:.7g}' for z in v],samples[v],logs[(v,0)],logs[(v,1)]] for i,v in enumerate(paired)])
 rows=[['Método','VP','FP','VN','FN','Precisão','Recall','F1']]
 for k,n in enumerate(['Árvore','Regressão']):
  a=[(samples[v],logs[(v,k)]) for v in paired]; v=metrics(*zip(*a)) if a else None; rows.append([n,*v[:4],*[f'{z:.3f}' for z in v[4:]]] if v else [n,*['—']*7])
 table(rows); p('VP: maligno identificado; FP: benigno classificado como maligno; VN: benigno identificado; FN: maligno classificado como benigno. Precisão = VP/(VP+FP); recall = VP/(VP+FN); F1 = 2 × precisão × recall/(precisão+recall). Denominador zero: métrica definida como zero.')
 p('7. Discussão e conclusão','Heading2'); p('A árvore aprende regras não lineares e a regressão logística combina as variáveis em um escore linear no logito. Falsos negativos merecem atenção especial. A amostra manual é selecionada pelo usuário; não representa prevalência clínica nem permite validar uso médico. '+('Os resultados acima permitem comparar as técnicas sem extrapolar para uso clínico.' if len(paired)>=12 else 'A comparação manual permanece pendente; não foram inventadas classificações.'))
 p('8. Código-fonte e referências','Heading2'); p('Código: <link href="sistema.py" color="blue">sistema.py</link> (arquivo entregue junto ao relatório; link relativo). Para uma URL pública, publicar os arquivos em repositório próprio. Documentação: <link href="https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_breast_cancer.html" color="blue">scikit-learn — base Wisconsin</link>.')
 def footer(c,doc): c.setFont('Helvetica',8); c.setFillColor(colors.HexColor('#38566a')); c.drawString(45,28,'SAD 2026 | Projeto acadêmico'); c.drawRightString(550,28,str(doc.page))
 SimpleDocTemplate(str(path),pagesize=A4,rightMargin=45,leftMargin=45,topMargin=40,bottomMargin=45).build(flow,onFirstPage=footer,onLaterPages=footer)
if __name__=='__main__': gerar({},BASE/'Relatorio_PRELIMINAR.pdf')
