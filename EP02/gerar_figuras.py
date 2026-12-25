"""Reproduz as cinco ilustrações didáticas do episódio."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)
AZUL, LARANJA, CINZA = "#215a91", "#ad512e", "#17253a"
plt.rcParams.update({"font.size": 13, "axes.titlesize": 16, "axes.labelsize": 13,
                     "figure.facecolor": "#f7f7f4", "axes.facecolor": "white",
                     "text.color": CINZA, "axes.labelcolor": CINZA})
def salvar(fig, nome):
    fig.savefig(OUT / nome, dpi=240, bbox_inches="tight", pad_inches=.2)
    plt.close(fig)

def plano():
    fig = plt.figure(figsize=(11, 6))
    ax = fig.add_subplot(121, projection="3d")
    rng = np.random.default_rng(42)
    p = rng.uniform(-1.2, 1.2, (28, 3))
    p = p[np.abs(p.sum(axis=1)) > .35]
    for classe, cor, marcador in [(1, AZUL, "o"), (0, LARANJA, "s")]:
        q = p[(p.sum(axis=1)>0)==classe]
        ax.scatter(*q.T, c=cor, marker=marcador, s=25)
    a, b = np.meshgrid(np.linspace(-1,1,15), np.linspace(-1,1,15))
    c = -a-b
    c[np.abs(c)>1.25] = np.nan
    ax.plot_surface(a,b,c,alpha=.24,color="#739ac2",edgecolor="#7895ac",linewidth=.2)
    for v, nome, cor, marcador in [((1,0,1),"A",AZUL,"o"),((-1,-1,0),"B",LARANJA,"s")]:
        ax.scatter(*v,c=cor,marker=marcador,s=65)
        ax.text(*v,nome,color=cor,weight="bold")
    ax.set(xlabel="$x_1$",ylabel="$x_2$",zlabel="$x_3$",xlim=(-1.4,1.4),ylim=(-1.4,1.4),zlim=(-1.4,1.4))
    ax.view_init(elev=23, azim=-55)
    right=fig.add_subplot(122); right.axis("off")
    right.text(.03,.83,"Plano separador",weight="bold",fontsize=18)
    right.text(.03,.68,r"$x_1+x_2+x_3=0$",fontsize=23)
    right.text(.03,.49,"● Classe 1",color=AZUL,weight="bold",fontsize=17)
    right.text(.03,.40,r"$s=x_1+x_2+x_3>0$"+"\n"+r"$A=(1,0,1)$ fornece $s=2$.")
    right.text(.03,.22,"■ Classe 0",color=LARANJA,weight="bold",fontsize=17)
    right.text(.03,.13,r"$s=x_1+x_2+x_3<0$"+"\n"+r"$B=(-1,-1,0)$ fornece $s=-2$.")
    fig.suptitle("Um plano separa duas classes",fontsize=23,weight="bold")
    salvar(fig,"Bishop_Separating_Plane_3D.png")

def tabela():
    fig,ax=plt.subplots(figsize=(11,5)); ax.axis("off")
    fig.suptitle("Das observações aos dados de treinamento",fontsize=22,weight="bold")
    ax.text(.02,.93,"Prever se um cliente comprará nos próximos 30 dias.",transform=ax.transAxes)
    ax.text(.02,.80,r"$\phi(x)=(x/30,\,\mathbf{1}\{x>30\})^{\mathsf{T}}$",fontsize=20,transform=ax.transAxes)
    ax.text(.55,.80,"Indicadora: 1 se x > 30; 0 caso contrário.",transform=ax.transAxes)
    headers=["Cliente","Entrada x\nDias desde a compra","Atributo u\nx/30","Atributo v\nMais de 30 dias","Rótulo t\nCompra em 30 dias"]
    rows=[["A","15","0,5","0","1 — Comprou"],["B","30","1,0","0","1 — Comprou"],["C","45","1,5","1","0 — Não comprou"],["D","60","2,0","1","0 — Não comprou"]]
    tab=ax.table(cellText=rows,colLabels=headers,cellLoc="center",colWidths=[.12,.24,.16,.18,.30],bbox=[.02,.16,.96,.55])
    tab.auto_set_font_size(False); tab.set_fontsize(12)
    for (r,c),cell in tab.get_celld().items():
        cell.set_edgecolor("#d6dce2")
        cell.set_facecolor("#d3e2f5" if r==3 else "#e8effb" if c in [2,3] else "white")
        if r in [0,3]: cell.set_text_props(weight="bold")
    ax.text(.02,.035,"Cada exemplo associa um vetor de atributos ao seu rótulo observado.",weight="bold",transform=ax.transAxes)
    salvar(fig,"Bishop_Feature_Map_Training_Data.png")

def distancia():
    fig,(ax,info)=plt.subplots(1,2,figsize=(11,5),gridspec_kw={"width_ratios":[1.4,1]})
    fig.suptitle("O que é a distância com sinal $d$?",weight="bold",fontsize=22)
    u=np.linspace(.5,2.5,200)
    ax.fill_between(u,u/3,1.35,color="#fae9df")
    ax.fill_between(u,0,u/3,color="#e1ebf9")
    ax.plot(u,u/3,color=CINZA,label="$u-3v=0$")
    C=np.array([1.5,1]); Q=np.array([1.65,.55]); n=np.array([1,-3])/np.sqrt(10)
    ax.plot([C[0],Q[0]],[C[1],Q[1]],"--",color=LARANJA)
    ax.scatter(*C,color=LARANJA); ax.scatter(*Q,color=CINZA)
    ax.text(1.23,1.06,r"$C=(1,5;1)$",color=LARANJA); ax.text(1.68,.49,"$Q$")
    ax.text(1.43,.75,"$|d|$",color=LARANJA)
    ax.annotate("",xy=Q+.34*n,xytext=Q,arrowprops={"arrowstyle":"->","color":AZUL,"lw":2})
    ax.text(1.9,.25,"Normal positiva",color=AZUL,fontsize=11)
    ax.set(xlim=(.5,2.5),ylim=(0,1.35),xlabel="Primeiro atributo $u$",ylabel="Segundo atributo $v$")
    ax.set_aspect("equal"); ax.legend(loc="upper left")
    info.axis("off"); info.text(0,.79,"Projeção sobre a normal unitária",weight="bold",fontsize=16)
    info.text(0,.64,r"$\widehat{\mathbf{w}}=\mathbf{w}/\|\mathbf{w}\|_2$",fontsize=19)
    info.text(0,.49,r"$d=\widehat{\mathbf{w}}^{\mathsf{T}}(\mathbf{z}-Q)$",fontsize=19)
    info.text(0,.32,"Cliente C",color=LARANJA,weight="bold",fontsize=16)
    info.text(0,.21,r"$Q=(1.65,0.55)$",fontsize=17)
    info.text(0,.08,r"$d=-1.5/\sqrt{10}\approx-0.474$",fontsize=17)
    info.text(0,-.02,"C encontra-se no lado negativo.",fontsize=12)
    fig.tight_layout(); salvar(fig,"Bishop_Signed_Distance.png")

def xor():
    fig,axes=plt.subplots(1,2,figsize=(10,5))
    fig.suptitle("Por que uma reta não separa o XOR?",fontsize=22,weight="bold")
    p=np.array([[0,0],[1,1],[0,1],[1,0]])
    for ax in axes:
        ax.scatter(*p[:2].T,marker="s",c=LARANJA,label="Saída 0",s=60,zorder=5)
        ax.scatter(*p[2:].T,c=AZUL,label="Saída 1",s=60,zorder=5)
        ax.set(xlim=(-.16,1.16),ylim=(-.16,1.16),xlabel="Entrada A",ylabel="Entrada B",xticks=[0,1],yticks=[0,1])
        ax.set_aspect("equal"); ax.grid(alpha=.15)
    axes[0].plot(*p[:2].T,c=LARANJA); axes[0].plot(*p[2:].T,c=AZUL)
    axes[0].scatter(.5,.5,s=38,c="white",edgecolor=CINZA,zorder=6)
    axes[0].set_title("Os segmentos se cruzam")
    a,b=np.meshgrid(np.linspace(-.16,1.16,300),np.linspace(-.16,1.16,300))
    s=a+b-2*a*b-.75
    axes[1].contourf(a,b,s,levels=[-10,0,10],colors=["#fae9df","#e1ebf9"])
    axes[1].contour(a,b,s,levels=[0],colors=[CINZA])
    axes[1].set_title("Uma fronteira não linear")
    fig.legend(*axes[0].get_legend_handles_labels(),loc="lower center",ncol=2,frameon=False)
    fig.tight_layout(rect=(0,.08,1,.92)); salvar(fig,"XOR_Infographic.png")

def escala():
    fig,axes=plt.subplots(1,2,figsize=(11,5))
    fig.suptitle("Escala de um vetor de pesos separador",fontsize=22,weight="bold")
    x=np.linspace(-1.5,1.5,300)
    for c,cor,ls in [(.5,AZUL,":"),(2,LARANJA,"--"),(5,"#187b6d","-")]:
        axes[0].plot(x,1/(1+np.exp(-c*x)),color=cor,ls=ls,label=f"c = {c:g}")
    axes[0].axhline(.5,color="gray",ls=":"); axes[0].axvline(0,color="gray",ls=":")
    axes[0].scatter([-1,1],[0,1],c=CINZA,s=24,zorder=6)
    axes[0].set(title="A fronteira permanece fixa",xlabel="Entrada $x$",ylabel="Probabilidade da classe 1",ylim=(-.04,1.04))
    axes[0].legend()
    c=np.linspace(0,7,300); loss=2*np.logaddexp(0,-c)
    axes[1].plot(c,loss,c=CINZA); axes[1].axhline(0,color="gray",ls=":")
    axes[1].scatter([.5,2,5],2*np.logaddexp(0,-np.array([.5,2,5])),c=[AZUL,LARANJA,"#187b6d"])
    axes[1].annotate(r"$\ell(5)\approx0.0134$",xy=(5,2*np.logaddexp(0,-5)),xytext=(4,.35),arrowprops={"arrowstyle":"->"})
    axes[1].set(title="A perda continua diminuindo",xlabel="Escala do peso $c$",ylabel="Log-verossimilhança negativa")
    for ax in axes: ax.grid(alpha=.2)
    fig.text(.5,.015,r"$p_c(x)=\sigma(cx)$;  $\ell(c)=2\log(1+e^{-c})$;  $L(c)\to 1$.",ha="center")
    fig.tight_layout(rect=(0,.06,1,.92)); salvar(fig,"Bishop_4_14_Visual.png")

if __name__ == "__main__":
    plano(); tabela(); distancia(); xor(); escala()
