import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import csv, math
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score
BASE=Path(__file__).resolve().parent
NAMES=['Árvore de Decisão','Regressão Logística']
FIELDS=['Raio médio','Textura média','Suavidade média','Concavidade média','Pontos côncavos médios']
d=load_breast_cancer(); X=d.data[:,[0,1,4,6,7]]; y=1-d.target
tr,te=train_test_split(np.arange(len(y)),test_size=.2,random_state=42,stratify=y)
models=[DecisionTreeClassifier(max_depth=4,min_samples_leaf=5,random_state=42),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42))]
for m in models: m.fit(X[tr],y[tr])
cases=np.array(sorted(te))
def metrics(a,b):
    vn,fp,fn,vp=confusion_matrix(a,b,labels=[0,1]).ravel(); return [int(vp),int(fp),int(vn),int(fn),precision_score(a,b,zero_division=0),recall_score(a,b,zero_division=0),f1_score(a,b,zero_division=0)]
validation=[metrics(y[te],m.predict(X[te])) for m in models]
with open(BASE/'casos.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';'); w.writerow(['Caso',*FIELDS,'Classe real']); w.writerows([[i+1,*X[j],y[j]] for i,j in enumerate(cases)])
class App:
 def __init__(self,root):
    self.root=root; root.title('SAD 2026 | Triagem acadêmica'); root.geometry('1010x730'); root.configure(bg='#edf3f7'); self.logs={}; self.samples={}; self.real=tk.StringVar(value='Desconhecido')
    style=ttk.Style(); style.theme_use('clam'); style.configure('TButton',font=('Arial',11),padding=7); style.configure('TLabel',font=('Arial',11)); style.configure('Treeview',rowheight=24,font=('Arial',10))
    tk.Label(root,text='SAD 2026  |  Classificação de tumores',font=('Arial',23,'bold'),bg='#14354b',fg='white',pady=14).pack(fill='x')
    tk.Label(root,text='Wisconsin UCI • Uso exclusivamente acadêmico • Classe 1 = maligno; 0 = benigno',bg='#edf3f7',fg='#38566a',font=('Arial',11)).pack(pady=8)
    body=ttk.Frame(root,padding=12); body.pack(fill='both',expand=True)
    left=ttk.LabelFrame(body,text='1. Entrada manual',padding=12); left.grid(row=0,column=0,sticky='nsew',padx=(0,12)); right=ttk.LabelFrame(body,text='2. Casos reservados para teste',padding=8); right.grid(row=0,column=1,sticky='nsew'); body.columnconfigure(1,weight=1)
    ttk.Label(left,text='Digite valores ou escolha uma amostra →').grid(row=0,columnspan=2,sticky='w')
    self.entries=[]
    for i,n in enumerate(FIELDS,1):
      ttk.Label(left,text=n).grid(row=i,column=0,sticky='w',pady=4); e=ttk.Entry(left,width=15); e.grid(row=i,column=1,padx=5); self.entries.append(e)
    self.method=tk.StringVar(value=NAMES[0]); ttk.Label(left,text='Método').grid(row=6,column=0,sticky='w'); ttk.Combobox(left,textvariable=self.method,values=NAMES,state='readonly',width=22).grid(row=6,column=1)
    ttk.Label(left,text='Diagnóstico real').grid(row=7,column=0,sticky='w'); ttk.Combobox(left,textvariable=self.real,values=['Desconhecido','Benigno','Maligno'],state='readonly',width=20).grid(row=7,column=1); ttk.Button(left,text='Classificar e registrar',command=self.classify).grid(row=8,columnspan=2,sticky='ew',pady=8)
    self.result=tk.Label(left,text='Aguardando entrada manual',font=('Arial',12,'bold'),fg='#14354b',wraplength=320,justify='left'); self.result.grid(row=9,columnspan=2,sticky='w')
    cols=('caso','raio','text','suav','conc','pontos','real'); table=ttk.Treeview(right,columns=cols,show='headings',height=12)
    for c,h,w in zip(cols,['Caso','Raio','Textura','Suav.','Concav.','Pontos','Real'],[45,67,65,70,70,70,42]): table.heading(c,text=h); table.column(c,width=w,anchor='center')
    for i,j in enumerate(cases): table.insert('', 'end',iid=str(i),values=[i+1,*[str(v) for v in X[j]],int(y[j])])
    scroll=ttk.Scrollbar(right,orient='vertical',command=table.yview); table.configure(yscrollcommand=scroll.set); scroll.pack(side='right',fill='y'); table.pack(fill='both',expand=True)
    def select(event):
      if not table.selection(): return
      j=cases[int(table.selection()[0])]
      for e,v in zip(self.entries,X[j]): e.delete(0,'end'); e.insert(0,str(v))
      self.real.set('Maligno' if y[j] else 'Benigno')
    table.bind('<<TreeviewSelect>>',select)
    ttk.Label(right,text='Escolha qualquer uma das 114 amostras ou digite livremente.').pack(pady=4)
    bottom=ttk.LabelFrame(body,text='3. Resultados dos testes manuais',padding=8); bottom.grid(row=1,columnspan=2,sticky='nsew',pady=10)
    self.summary=tk.StringVar(); ttk.Label(bottom,textvariable=self.summary,justify='left').pack(anchor='w'); self.refresh()
    ttk.Button(bottom,text='Gerar relatório PDF final',command=self.export).pack(anchor='w',pady=5)
    ttk.Label(bottom,text='Relatório final: pelo menos 12 entradas com diagnóstico real, testadas pelos dois métodos.').pack(anchor='w')
    self.load()
 def load(self):
    import json
    p=BASE/'testes_livres.json'
    if p.exists():
      for r in json.loads(p.read_text(encoding='utf-8')):
        key=tuple(r['valores']); self.samples[key]=r['real']; self.logs[(key,r['metodo'])]=r['previsto']
    self.refresh()
 def save(self):
    import json
    (BASE/'testes_livres.json').write_text(json.dumps([dict(valores=list(v),real=self.samples[v],metodo=k,previsto=p) for (v,k),p in self.logs.items()],indent=2),encoding='utf-8')
 def paired(self):
    return [v for v,r in self.samples.items() if r is not None and (v,0) in self.logs and (v,1) in self.logs]
 def refresh(self):
    paired=self.paired(); lines=[f'Entradas completas com diagnóstico conhecido: {len(paired)}/12 | Classificações registradas: {len(self.logs)}']
    for k,n in enumerate(NAMES):
      a=[(self.samples[v],self.logs[(v,k)]) for v in paired]; lines.append(n+(' | VP=%d FP=%d VN=%d FN=%d | Precisão %.3f | Recall %.3f | F1 %.3f'%tuple(metrics(*zip(*a))) if a else ' | Aguardando pares de testes'))
    self.summary.set('\n'.join(lines))
 def classify(self):
    try:
      k=NAMES.index(self.method.get()); vals=np.array([float(e.get().replace(',','.')) for e in self.entries]); assert np.isfinite(vals).all() and (vals>=0).all()
    except Exception: messagebox.showerror('Entrada inválida','Preencha os cinco campos com números válidos.'); return
    key=tuple(float(v) for v in vals); real={'Desconhecido':None,'Benigno':0,'Maligno':1}[self.real.get()]
    match=[j for j in cases if np.allclose(vals,X[j],rtol=0,atol=1e-8)]
    if match:
      real=int(y[match[0]]); self.real.set('Maligno' if real else 'Benigno')
    elif real is not None:
      if not messagebox.askyesno('Diagnóstico informado','Confirme que a classe real vem de uma fonte independente e não foi inferida pelo modelo.'): return
    if key in self.samples and self.samples[key] is not None and real is not None and self.samples[key]!=real:
      messagebox.showerror('Classe conflitante','Esta entrada já tem outro diagnóstico real registrado.'); return
    if real is None and key in self.samples: real=self.samples[key]
    m=models[k]; pred=int(m.predict([vals])[0]); score=m.predict_proba([vals])[0,1]; self.result.config(text=f'Classe {pred}: {"Maligno" if pred else "Benigno"}\nEscore: {score:.1%}\n'+('Sem diagnóstico real: fora das métricas.' if real is None else 'Teste registrado com diagnóstico conhecido.')+'\nUso acadêmico, não diagnóstico.',fg='#a43131' if pred else '#176444')
    self.samples[key]=real; self.logs[(key,k)]=pred; self.save(); self.refresh()
 def export(self):
    paired=self.paired()
    if len(paired)<12: messagebox.showwarning('Pendente','Teste pelo menos 12 entradas com diagnóstico conhecido pelos dois métodos.'); return
    from relatorio import gerar
    gerar(self.logs,BASE/'Relatorio_FINAL.pdf',self.samples); messagebox.showinfo('PDF','Relatório salvo na pasta do sistema.')
if __name__=='__main__':
 root=tk.Tk(); App(root); root.mainloop()
